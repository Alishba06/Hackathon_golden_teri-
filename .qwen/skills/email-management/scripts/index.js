#!/usr/bin/env node
/**
 * Email MCP Server - Gmail Integration
 * Uses the Model Context Protocol SDK to expose Gmail tools
 */

import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';
import { fileURLToPath } from 'url';
import { dirname, resolve } from 'path';
import { readFileSync, writeFileSync } from 'fs';
import { google } from 'googleapis';
import { authenticate } from '@google-cloud/local-auth';

const __dirname = dirname(fileURLToPath(import.meta.url));
const VAULT_DIR = resolve(__dirname, '../../../../..');

// Paths for credentials
const CREDENTIALS_PATH = resolve(VAULT_DIR, 'credentials.json');
const TOKEN_PATH = resolve(VAULT_DIR, 'token.json');

// Create MCP server
const server = new McpServer({
  name: 'gmail-mcp',
  version: '1.0.0',
});

/**
 * Get Gmail API service
 */
async function getGmailService() {
  const credentials = JSON.parse(readFileSync(CREDENTIALS_PATH, 'utf-8'));
  
  let oauth2Client;
  
  if (readFileSync(TOKEN_PATH, 'utf-8')) {
    const token = JSON.parse(readFileSync(TOKEN_PATH, 'utf-8'));
    oauth2Client = new google.auth.OAuth2(
      credentials.web.client_id,
      credentials.web.client_secret,
      credentials.web.redirect_uris[0]
    );
    oauth2Client.setCredentials(token);
  } else {
    // Need to authenticate
    oauth2Client = await authenticate({
      keyfilePath: CREDENTIALS_PATH,
      scopes: ['https://www.googleapis.com/auth/gmail.modify']
    });
    
    // Save token for future use
    writeFileSync(TOKEN_PATH, JSON.stringify(oauth2Client.credentials));
  }
  
  return google.gmail({ version: 'v1', auth: oauth2Client });
}

/**
 * Send email tool
 */
server.tool(
  'send_email',
  'Send an email via Gmail',
  {
    to: z.string().describe('Recipient email address'),
    subject: z.string().describe('Email subject'),
    body: z.string().describe('Email body text'),
    cc: z.string().optional().describe('CC recipient'),
    bcc: z.string().optional().describe('BCC recipient'),
  },
  async ({ to, subject, body, cc, bcc }) => {
    try {
      const gmail = await getGmailService();
      
      // Create email message
      const parts = [];
      parts.push(`To: ${to}\r\n`);
      if (cc) parts.push(`Cc: ${cc}\r\n`);
      parts.push(`From: me\r\n`);
      parts.push(`Subject: ${subject}\r\n`);
      parts.push(`Content-Type: text/plain; charset=utf-8\r\n\r\n`);
      parts.push(body);
      
      const rawMessage = parts.join('');
      const encodedMessage = Buffer.from(rawMessage).toString('base64')
        .replace(/\+/g, '-')
        .replace(/\//g, '_')
        .replace(/=+$/, '');
      
      const response = await gmail.users.messages.send({
        userId: 'me',
        requestBody: {
          raw: encodedMessage
        }
      });
      
      return {
        content: [
          {
            type: 'text',
            text: `Email sent successfully! Message ID: ${response.data.id}, Thread ID: ${response.data.threadId}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error sending email: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Search emails tool
 */
server.tool(
  'search_emails',
  'Search Gmail inbox',
  {
    query: z.string().describe('Gmail search query (e.g., "is:unread", "from:example@gmail.com", "subject:invoice")'),
    maxResults: z.number().default(10).describe('Maximum results to return'),
  },
  async ({ query, maxResults }) => {
    try {
      const gmail = await getGmailService();
      
      const response = await gmail.users.messages.list({
        userId: 'me',
        q: query,
        maxResults: maxResults
      });
      
      const messages = response.data.messages || [];
      
      if (messages.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: 'No emails found matching your query.'
            }
          ]
        };
      }
      
      // Get details for each message
      const emailDetails = [];
      for (const msg of messages.slice(0, 5)) { // Limit to 5 for readability
        const detail = await gmail.users.messages.get({
          userId: 'me',
          id: msg.id
        });
        
        const headers = detail.data.payload.headers;
        const from = headers.find(h => h.name === 'From')?.value || 'Unknown';
        const subject = headers.find(h => h.name === 'Subject')?.value || 'No subject';
        const date = headers.find(h => h.name === 'Date')?.value || 'Unknown';
        
        // Get snippet
        const snippet = Buffer.from(detail.data.snippet || '', 'base64').toString('utf-8');
        
        emailDetails.push({
          id: msg.id,
          from,
          subject,
          date,
          snippet: snippet.substring(0, 100)
        });
      }
      
      return {
        content: [
          {
            type: 'text',
            text: `Found ${messages.length} emails:\n\n` + 
              emailDetails.map(e => 
                `📧 From: ${e.from}\n` +
                `   Subject: ${e.subject}\n` +
                `   Date: ${e.date}\n` +
                `   Preview: ${e.snippet}...\n`
              ).join('\n')
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error searching emails: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Read email tool
 */
server.tool(
  'read_email',
  'Read a specific email by ID',
  {
    messageId: z.string().describe('Gmail message ID'),
  },
  async ({ messageId }) => {
    try {
      const gmail = await getGmailService();
      
      const response = await gmail.users.messages.get({
        userId: 'me',
        id: messageId,
        format: 'full'
      });
      
      const headers = response.data.payload.headers;
      const from = headers.find(h => h.name === 'From')?.value || 'Unknown';
      const to = headers.find(h => h.name === 'To')?.value || 'Unknown';
      const subject = headers.find(h => h.name === 'Subject')?.value || 'No subject';
      const date = headers.find(h => h.name === 'Date')?.value || 'Unknown';
      
      // Get body content
      let body = '';
      if (response.data.payload.parts) {
        for (const part of response.data.payload.parts) {
          if (part.mimeType === 'text/plain' && part.body.data) {
            body = Buffer.from(part.body.data, 'base64').toString('utf-8');
            break;
          }
        }
      } else if (response.data.payload.body.data) {
        body = Buffer.from(response.data.payload.body.data, 'base64').toString('utf-8');
      }
      
      return {
        content: [
          {
            type: 'text',
            text: `From: ${from}\n` +
              `To: ${to}\n` +
              `Subject: ${subject}\n` +
              `Date: ${date}\n\n` +
              `---\n${body}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error reading email: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Mark email as read tool
 */
server.tool(
  'mark_read',
  'Mark an email as read',
  {
    messageId: z.string().describe('Gmail message ID'),
  },
  async ({ messageId }) => {
    try {
      const gmail = await getGmailService();
      
      await gmail.users.messages.modify({
        userId: 'me',
        id: messageId,
        requestBody: {
          removeLabelIds: ['UNREAD']
        }
      });
      
      return {
        content: [
          {
            type: 'text',
            text: `Message ${messageId} marked as read.`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error marking email as read: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Archive email tool
 */
server.tool(
  'archive_email',
  'Archive an email',
  {
    messageId: z.string().describe('Gmail message ID'),
  },
  async ({ messageId }) => {
    try {
      const gmail = await getGmailService();
      
      await gmail.users.messages.modify({
        userId: 'me',
        id: messageId,
        requestBody: {
          removeLabelIds: ['INBOX']
        }
      });
      
      return {
        content: [
          {
            type: 'text',
            text: `Message ${messageId} archived.`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error archiving email: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

// Start server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Gmail MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
