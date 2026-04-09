/**
 * Odoo MCP Server
 * 
 * Provides Model Context Protocol interface for Odoo ERP integration.
 * Implements Odoo 19+ External JSON-RPC API.
 * 
 * Capabilities:
 * - create_invoice: Create customer/vendor invoices
 * - record_payment: Record payments received/made
 * - list_invoices: List invoices with filtering
 * - get_account_balance: Get account balances
 * - create_journal_entry: Create accounting journal entries
 * - list_partners: List customers and vendors
 * - get_business_metrics: Get revenue and financial metrics
 * - health_check: Check Odoo connection status
 * 
 * Usage:
 *   npx @modelcontextprotocol/server-odoo
 *   
 * Or with Claude Code MCP configuration:
 *   {
 *     "name": "odoo",
 *     "command": "node",
 *     "args": ["/path/to/odoo_mcp/index.js"],
 *     "env": {
 *       "ODOO_URL": "http://localhost:8069",
 *       "ODOO_DB": "ai_employee_db",
 *       "ODOO_API_KEY": "your_key"
 *     }
 *   }
 */

import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';
import dotenv from 'dotenv';
import { OdooClient } from './odoo_client.js';

// Load environment variables
dotenv.config();

// Logger utility
const logger = {
  info: (...args) => console.error('[INFO]', ...args),
  warn: (...args) => console.error('[WARN]', ...args),
  error: (...args) => console.error('[ERROR]', ...args),
  debug: (...args) => console.error('[DEBUG]', ...args)
};

// Initialize Odoo client
const odooClient = new OdooClient({
  url: process.env.ODOO_URL || 'http://localhost:8069',
  db: process.env.ODOO_DB || 'ai_employee_db',
  apiKey: process.env.ODOO_API_KEY,
  username: process.env.ODOO_USERNAME || 'admin',
  password: process.env.ODOO_PASSWORD || 'admin',
  logger
});

// Create MCP server
const server = new McpServer({
  name: 'odoo-mcp',
  version: '1.0.0',
  description: 'Odoo ERP integration for AI Employee - Gold Tier'
});

// Register tools

/**
 * Health check - verify Odoo connection
 */
server.tool(
  'health_check',
  'Check Odoo connection health and authentication status',
  {},
  async () => {
    try {
      const health = await odooClient.healthCheck();
      return {
        content: [
          {
            type: 'text',
            text: `Odoo Health Status:\n${JSON.stringify(health, null, 2)}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Health check failed: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get account balances
 */
server.tool(
  'get_account_balance',
  'Get account balances from Odoo. Optionally filter by account code.',
  {
    accountCode: z.string().optional().describe('Account code to filter by (e.g., "1000" for Cash)')
  },
  async ({ accountCode }) => {
    try {
      const accounts = await odooClient.getAccountBalance(accountCode);
      
      if (accounts.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: accountCode 
                ? `No account found with code: ${accountCode}`
                : 'No accounts found'
            }
          ]
        };
      }

      const formatted = accounts.map(acc => 
        `${acc.code} - ${acc.name}: $${acc.balance.toFixed(2)} (${acc.type})`
      ).join('\n');

      return {
        content: [
          {
            type: 'text',
            text: `Account Balances:\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting account balance: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * List invoices
 */
server.tool(
  'list_invoices',
  'List invoices from Odoo with optional filtering',
  {
    limit: z.number().default(10).describe('Maximum number of invoices to return'),
    state: z.string().optional().describe('Filter by state: draft, posted, cancelled'),
    partnerId: z.number().optional().describe('Filter by partner/customer ID')
  },
  async ({ limit, state, partnerId }) => {
    try {
      const invoices = await odooClient.listInvoices({ limit, state, partnerId });
      
      if (invoices.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: 'No invoices found'
            }
          ]
        };
      }

      const formatted = invoices.map(inv => 
        `#${inv.number} - ${inv.partner}: $${inv.total.toFixed(2)} (Due: $${inv.due.toFixed(2)}) - ${inv.status} - Due: ${inv.dueDate}`
      ).join('\n');

      return {
        content: [
          {
            type: 'text',
            text: `Invoices (showing ${invoices.length}):\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error listing invoices: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * List partners (customers/vendors)
 */
server.tool(
  'list_partners',
  'List customers and vendors from Odoo',
  {
    limit: z.number().default(20).describe('Maximum number of partners to return'),
    customer: z.boolean().default(true).describe('Include customers'),
    supplier: z.boolean().default(false).describe('Include suppliers')
  },
  async ({ limit, customer, supplier }) => {
    try {
      const partners = await odooClient.listPartners({ limit, customer, supplier });
      
      if (partners.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: 'No partners found'
            }
          ]
        };
      }

      const formatted = partners.map(p => 
        `${p.name} (${p.email || 'no email'}) - ${p.phone || 'no phone'} - Customer: ${p.isCustomer}, Supplier: ${p.isSupplier}`
      ).join('\n');

      return {
        content: [
          {
            type: 'text',
            text: `Partners (showing ${partners.length}):\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error listing partners: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Create invoice
 */
server.tool(
  'create_invoice',
  'Create a new invoice in Odoo. Requires human approval before posting.',
  {
    partnerId: z.number().describe('Partner/Customer ID'),
    invoiceDate: z.string().optional().describe('Invoice date (YYYY-MM-DD), defaults to today'),
    dueDate: z.string().optional().describe('Due date (YYYY-MM-DD), defaults to invoice date'),
    lines: z.array(z.object({
      name: z.string().describe('Line item description'),
      quantity: z.number().default(1).describe('Quantity'),
      priceUnit: z.number().describe('Unit price'),
      productId: z.number().optional().describe('Product ID if applicable')
    })).describe('Invoice line items'),
    invoiceType: z.string().default('out_invoice').describe('Type: out_invoice, in_invoice, out_refund, in_refund')
  },
  async ({ partnerId, invoiceDate, dueDate, lines, invoiceType }) => {
    try {
      // Format lines for Odoo client
      const formattedLines = lines.map(line => ({
        name: line.name,
        quantity: line.quantity,
        price_unit: line.priceUnit,
        product_id: line.productId
      }));

      const result = await odooClient.createInvoice({
        partnerId,
        invoiceDate,
        dueDate,
        lines: formattedLines,
        invoiceType
      });

      // Calculate total
      const total = lines.reduce((sum, line) => sum + (line.quantity * line.priceUnit), 0);

      return {
        content: [
          {
            type: 'text',
            text: `✅ Invoice Created (Draft)\n` +
                  `Invoice ID: ${result.id}\n` +
                  `Partner ID: ${partnerId}\n` +
                  `Total: $${total.toFixed(2)}\n` +
                  `Status: Draft (requires approval to post)\n\n` +
                  `⚠️ ACTION REQUIRED: This invoice is in draft status. ` +
                  `Move the approval file to /Approved to post this invoice.`
          }
        ],
        metadata: {
          invoiceId: result.id,
          requiresApproval: true,
          total
        }
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error creating invoice: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Record payment
 */
server.tool(
  'record_payment',
  'Record a payment received or made in Odoo. Requires human approval.',
  {
    invoiceId: z.number().describe('Invoice ID to pay'),
    amount: z.number().describe('Payment amount'),
    paymentDate: z.string().optional().describe('Payment date (YYYY-MM-DD), defaults to today'),
    paymentMethod: z.string().default('manual').describe('Payment method'),
    reference: z.string().optional().describe('Payment reference/note')
  },
  async ({ invoiceId, amount, paymentDate, paymentMethod, reference }) => {
    try {
      const result = await odooClient.recordPayment({
        invoiceId,
        amount,
        paymentDate,
        paymentMethod,
        reference
      });

      return {
        content: [
          {
            type: 'text',
            text: `✅ Payment Recorded\n` +
                  `Payment ID: ${result.id}\n` +
                  `Invoice ID: ${invoiceId}\n` +
                  `Amount: $${amount.toFixed(2)}\n` +
                  `Status: Draft (requires approval to post)\n\n` +
                  `⚠️ ACTION REQUIRED: This payment is in draft status. ` +
                  `Move the approval file to /Approved to post this payment.`
          }
        ],
        metadata: {
          paymentId: result.id,
          requiresApproval: true,
          amount
        }
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error recording payment: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Create journal entry
 */
server.tool(
  'create_journal_entry',
  'Create an accounting journal entry in Odoo. Requires human approval.',
  {
    date: z.string().optional().describe('Entry date (YYYY-MM-DD), defaults to today'),
    ref: z.string().describe('Reference/description'),
    lineItems: z.array(z.object({
      accountId: z.number().describe('Account ID'),
      name: z.string().optional().describe('Line description'),
      debit: z.number().default(0).describe('Debit amount'),
      credit: z.number().default(0).describe('Credit amount')
    })).describe('Journal lines (must balance)'),
    journalId: z.number().default(1).describe('Journal ID')
  },
  async ({ date, ref, lineItems, journalId }) => {
    try {
      // Validate debits = credits
      const totalDebit = lineItems.reduce((sum, line) => sum + line.debit, 0);
      const totalCredit = lineItems.reduce((sum, line) => sum + line.credit, 0);
      
      if (Math.abs(totalDebit - totalCredit) > 0.01) {
        return {
          content: [
            {
              type: 'text',
              text: `❌ Journal entry unbalanced!\nDebits: $${totalDebit.toFixed(2)}\nCredits: $${totalCredit.toFixed(2)}\n\nDebits must equal credits.`
            }
          ],
          isError: true
        };
      }

      const formattedLines = lineItems.map(line => ({
        account_id: line.accountId,
        name: line.name || ref,
        debit: line.debit,
        credit: line.credit
      }));

      const result = await odooClient.createJournalEntry({
        date,
        ref,
        lineItems: formattedLines,
        journalId
      });

      return {
        content: [
          {
            type: 'text',
            text: `✅ Journal Entry Created (Draft)\n` +
                  `Entry ID: ${result.id}\n` +
                  `Reference: ${ref}\n` +
                  `Date: ${date || 'today'}\n` +
                  `Amount: $${totalDebit.toFixed(2)}\n` +
                  `Status: Draft (requires approval to post)\n\n` +
                  `⚠️ ACTION REQUIRED: This entry is in draft status. ` +
                  `Move the approval file to /Approved to post.`
          }
        ],
        metadata: {
          entryId: result.id,
          requiresApproval: true,
          amount: totalDebit
        }
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error creating journal entry: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get business metrics
 */
server.tool(
  'get_business_metrics',
  'Get business financial metrics for CEO briefing',
  {
    period: z.string().default('month').describe('Period: week, month, quarter')
  },
  async ({ period }) => {
    try {
      const metrics = await odooClient.getBusinessMetrics(period);
      
      return {
        content: [
          {
            type: 'text',
            text: `Business Metrics - ${period.charAt(0).toUpperCase() + period.slice(1)}\n` +
                  `Period: ${metrics.startDate} to today\n\n` +
                  `💰 Revenue: $${metrics.totalRevenue.toFixed(2)}\n` +
                  `📊 Outstanding: $${metrics.totalOutstanding.toFixed(2)}\n` +
                  `📄 Invoices: ${metrics.invoiceCount} total\n` +
                  `✅ Paid: ${metrics.paidCount}\n` +
                  `⏳ Unpaid: ${metrics.unpaidCount}`
          }
        ],
        metadata: metrics
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting business metrics: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

// Start the server
async function main() {
  try {
    logger.info('Starting Odoo MCP Server...');
    
    const transport = new StdioServerTransport();
    await server.connect(transport);
    
    logger.info('Odoo MCP Server running on stdio');
    
    // Test connection on startup
    try {
      const health = await odooClient.healthCheck();
      logger.info(`Connected to Odoo: ${health.status}`);
    } catch (error) {
      logger.warn(`Could not connect to Odoo: ${error.message}`);
      logger.warn('Server will continue but Odoo operations will fail until connection is established');
    }
  } catch (error) {
    logger.error('Failed to start server:', error);
    process.exit(1);
  }
}

main();
