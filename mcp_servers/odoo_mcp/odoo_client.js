/**
 * Odoo JSON-RPC Client
 * Implements Odoo 19+ External API specification
 * Reference: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
 */

import axios from 'axios';

export class OdooClient {
  constructor(config) {
    this.url = config.url || 'http://localhost:8069';
    this.db = config.db || 'ai_employee_db';
    this.apiKey = config.apiKey;
    this.username = config.username || 'admin';
    this.password = config.password || 'admin';
    this.uid = null;
    this.logger = config.logger || console;
  }

  /**
   * Make a JSON-RPC call to Odoo
   */
  async jsonrpc(endpoint, params) {
    const url = `${this.url}/${endpoint}`;
    
    try {
      const response = await axios.post(url, {
        jsonrpc: '2.0',
        method: 'call',
        params: params,
        id: Math.floor(Math.random() * 1000000)
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      });

      if (response.data.error) {
        throw new Error(response.data.error.data.message);
      }

      return response.data.result;
    } catch (error) {
      this.logger.error(`Odoo JSON-RPC error (${endpoint}):`, error.message);
      throw error;
    }
  }

  /**
   * Authenticate with Odoo and get user ID
   */
  async authenticate() {
    try {
      const result = await this.jsonrpc('json/authenticate', {
        db: this.db,
        login: this.username,
        password: this.password,
        api_key: this.apiKey
      });

      this.uid = result.uid;
      
      if (!this.uid) {
        throw new Error('Authentication failed - invalid credentials');
      }

      this.logger.info(`Authenticated as user ${this.uid}`);
      return this.uid;
    } catch (error) {
      this.logger.error('Authentication error:', error.message);
      throw error;
    }
  }

  /**
   * Execute Odoo model method
   */
  async execute(model, method, args = [], kwargs = {}) {
    if (!this.uid) {
      await this.authenticate();
    }

    const params = {
      model: model,
      method: method,
      args: args,
      kwargs: {
        ...kwargs,
        uid: this.uid
      }
    };

    return await this.jsonrpc('json/call_kw', params);
  }

  /**
   * Search for records
   */
  async search(model, domain = [], options = {}) {
    return await this.execute(model, 'search', [domain], options);
  }

  /**
   * Search and read records
   */
  async searchRead(model, domain = [], fields = [], options = {}) {
    return await this.execute(model, 'search_read', [domain, fields], options);
  }

  /**
   * Create a record
   */
  async create(model, values) {
    return await this.execute(model, 'create', [values]);
  }

  /**
   * Write (update) a record
   */
  async write(model, ids, values) {
    return await this.execute(model, 'write', [ids, values]);
  }

  /**
   * Delete a record
   */
  async unlink(model, ids) {
    return await this.execute(model, 'unlink', [ids]);
  }

  /**
   * Get record fields
   */
  async getFields(model) {
    return await this.execute(model, 'fields_get');
  }

  /**
   * Get record by ID
   */
  async read(model, ids, fields = []) {
    return await this.execute(model, 'read', [ids, fields]);
  }

  /**
   * Get account balance
   */
  async getAccountBalance(accountCode = null) {
    const domain = accountCode ? [['code', '=', accountCode]] : [];
    
    const accounts = await this.searchRead('account.account', domain, [
      'id', 'name', 'code', 'balance', 'user_type_id'
    ]);

    return accounts.map(acc => ({
      id: acc.id,
      name: acc.name,
      code: acc.code,
      balance: acc.balance,
      type: acc.user_type_id?.[1] || 'Unknown'
    }));
  }

  /**
   * Create an invoice
   */
  async createInvoice(invoiceData) {
    const {
      partnerId,
      invoiceDate = new Date().toISOString().split('T')[0],
      dueDate,
      lines = [],
      invoiceType = 'out_invoice' // out_invoice, in_invoice, out_refund, in_refund
    } = invoiceData;

    // Create invoice header
    const invoiceValues = {
      move_type: invoiceType,
      partner_id: partnerId,
      invoice_date: invoiceDate,
      invoice_date_due: dueDate || invoiceDate,
      invoice_line_ids: []
    };

    // Add invoice lines
    for (const line of lines) {
      invoiceValues.invoice_line_ids.push([0, 0, {
        name: line.name || 'Service',
        quantity: line.quantity || 1,
        price_unit: line.price_unit || 0,
        product_id: line.product_id || null
      }]);
    }

    const invoiceId = await this.create('account.move', invoiceValues);
    
    return {
      id: invoiceId,
      message: 'Invoice created successfully',
      requiresApproval: true
    };
  }

  /**
   * Record a payment
   */
  async recordPayment(paymentData) {
    const {
      invoiceId,
      amount,
      paymentDate = new Date().toISOString().split('T')[0],
      paymentMethod = 'manual',
      reference
    } = paymentData;

    // Create payment record
    const paymentValues = {
      payment_type: 'inbound', // inbound = receive, outbound = send
      payment_method_line_id: 1, // Default payment method
      partner_id: null, // Will be derived from invoice
      amount: amount,
      date: paymentDate,
      ref: reference || `Payment for invoice ${invoiceId}`,
      move_id: invoiceId
    };

    const paymentId = await this.create('account.payment', paymentValues);
    
    return {
      id: paymentId,
      message: 'Payment recorded successfully',
      requiresApproval: true
    };
  }

  /**
   * List invoices
   */
  async listInvoices(options = {}) {
    const {
      limit = 10,
      offset = 0,
      state = null,
      partnerId = null
    } = options;

    const domain = [];
    
    if (state) {
      domain.push(['state', '=', state]);
    }
    
    if (partnerId) {
      domain.push(['partner_id', '=', partnerId]);
    }

    const invoices = await this.searchRead('account.move', domain, [
      'id', 'name', 'partner_id', 'invoice_date', 'invoice_date_due',
      'amount_total', 'amount_residual', 'state', 'move_type'
    ], {
      limit,
      offset,
      order: 'invoice_date desc'
    });

    return invoices.map(inv => ({
      id: inv.id,
      number: inv.name,
      partner: inv.partner_id?.[1] || 'Unknown',
      date: inv.invoice_date,
      dueDate: inv.invoice_date_due,
      total: inv.amount_total,
      due: inv.amount_residual,
      status: inv.state,
      type: inv.move_type
    }));
  }

  /**
   * List partners (customers/vendors)
   */
  async listPartners(options = {}) {
    const {
      limit = 20,
      customer = true,
      supplier = false
    } = options;

    const domain = [];
    
    if (customer) {
      domain.push(['customer_rank', '>', 0]);
    }
    
    if (supplier) {
      domain.push(['supplier_rank', '>', 0]);
    }

    const partners = await this.searchRead('res.partner', domain, [
      'id', 'name', 'email', 'phone', 'customer_rank', 'supplier_rank'
    ], {
      limit
    });

    return partners.map(p => ({
      id: p.id,
      name: p.name,
      email: p.email,
      phone: p.phone,
      isCustomer: p.customer_rank > 0,
      isSupplier: p.supplier_rank > 0
    }));
  }

  /**
   * Create journal entry
   */
  async createJournalEntry(entryData) {
    const {
      date = new Date().toISOString().split('T')[0],
      ref,
      lineItems = [],
      journalId = 1
    } = entryData;

    const moveValues = {
      journal_id: journalId,
      date: date,
      ref: ref || 'Journal Entry',
      line_ids: []
    };

    // Add debit/credit lines
    for (const line of lineItems) {
      moveValues.line_ids.push([0, 0, {
        account_id: line.account_id,
        name: line.name || ref || 'Entry',
        debit: line.debit || 0,
        credit: line.credit || 0
      }]);
    }

    const entryId = await this.create('account.move', moveValues);
    
    return {
      id: entryId,
      message: 'Journal entry created successfully',
      requiresApproval: true
    };
  }

  /**
   * Get business metrics summary
   */
  async getBusinessMetrics(period = 'month') {
    const now = new Date();
    const startDate = new Date();
    
    if (period === 'month') {
      startDate.setDate(1);
    } else if (period === 'week') {
      startDate.setDate(now.getDate() - 7);
    } else if (period === 'quarter') {
      startDate.setMonth(now.getMonth() - 3);
    }

    const startDateStr = startDate.toISOString().split('T')[0];

    // Get invoices for period
    const invoices = await this.searchRead('account.move', [
      ['move_type', 'in', ['out_invoice', 'out_refund']],
      ['invoice_date', '>=', startDateStr]
    ], ['amount_total', 'amount_residual', 'state']);

    const totalRevenue = invoices
      .filter(inv => inv.move_type === 'out_invoice')
      .reduce((sum, inv) => sum + (inv.amount_total || 0), 0);
    
    const totalOutstanding = invoices
      .filter(inv => inv.state === 'posted')
      .reduce((sum, inv) => sum + (inv.amount_residual || 0), 0);

    return {
      period: period,
      startDate: startDateStr,
      totalRevenue: totalRevenue,
      totalOutstanding: totalOutstanding,
      invoiceCount: invoices.length,
      paidCount: invoices.filter(inv => inv.amount_residual === 0).length,
      unpaidCount: invoices.filter(inv => inv.amount_residual > 0).length
    };
  }

  /**
   * Check connection health
   */
  async healthCheck() {
    try {
      await this.authenticate();
      return {
        status: 'healthy',
        url: this.url,
        database: this.db,
        userId: this.uid
      };
    } catch (error) {
      return {
        status: 'unhealthy',
        error: error.message
      };
    }
  }
}
