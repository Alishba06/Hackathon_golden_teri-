# Qwen Code MCP Server Configuration

This guide shows how to configure **Qwen Code** to use the Facebook MCP server (and other MCP servers) for your AI Employee project.

## Overview

Your Facebook integration **already uses the Facebook Graph API** (not Playwright). The MCP server is implemented in:
- `mcp_servers/facebook_mcp/index.js` - Server implementation
- `mcp_servers/facebook_mcp/facebook_client.js` - Graph API v18.0 client

## Prerequisites

1. **Node.js** v18+ installed
2. **Facebook Developer Account** at [developers.facebook.com](https://developers.facebook.com)
3. **Facebook Page** with admin access

## Step 1: Install Facebook MCP Dependencies

```bash
cd G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault\mcp_servers\facebook_mcp
npm install
```

## Step 2: Configure Facebook Credentials

1. Create a Facebook App at [developers.facebook.com](https://developers.facebook.com):
   - Select **Business** app type
   - Add **Facebook Login** product
   - Set redirect URI to `https://localhost`

2. Get a **Long-Lived Page Access Token**:
   - Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
   - Select your app
   - Request permissions: `pages_manage_posts`, `pages_read_engagement`, `pages_manage_metadata`
   - Generate token and exchange for long-lived token

3. Copy `.env.example` to `.env`:
   ```bash
   cd mcp_servers/facebook_mcp
   copy .env.example .env
   ```

4. Edit `mcp_servers/facebook_mcp/.env`:
   ```env
   FACEBOOK_PAGE_ID=your_page_id_here
   FACEBOOK_ACCESS_TOKEN=your_long_lived_token_here
   INSTAGRAM_ACCOUNT_ID=your_ig_account_id_here  # Optional
   LOG_LEVEL=info
   FACEBOOK_API_VERSION=v18.0
   ```

## Step 3: Configure Qwen Code MCP Settings

Qwen Code supports MCP servers via configuration. Create or edit the MCP config file:

### Option A: Project-Level Config (Recommended)

Create `.qwen/mcp.json` in your project root:

```json
{
  "mcpServers": {
    "facebook": {
      "command": "node",
      "args": [
        "G:\\ALISHBA VVC\\governor house work\\governor-house-quater-4-work\\start-hackthons\\hackathon_0_part_1\\AI_Employee_Vault\\mcp_servers\\facebook_mcp\\index.js"
      ],
      "env": {
        "FACEBOOK_PAGE_ID": "your_page_id",
        "FACEBOOK_ACCESS_TOKEN": "your_access_token",
        "INSTAGRAM_ACCOUNT_ID": "your_ig_account_id"
      }
    },
    "odoo": {
      "command": "node",
      "args": [
        "G:\\ALISHBA VVC\\governor house work\\governor-house-quater-4-work\\start-hackthons\\hackathon_0_part_1\\AI_Employee_Vault\\mcp_servers\\odoo_mcp\\index.js"
      ],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "your_db",
        "ODOO_API_KEY": "your_api_key"
      }
    }
  }
}
```

### Option B: Global Config

Create `%APPDATA%\Qwen\mcp.json` (Windows) or `~/.config/Qwen/mcp.json` (Linux/Mac):

```json
{
  "mcpServers": {
    "facebook": {
      "command": "node",
      "args": [
        "G:\\ALISHBA VVC\\governor house work\\governor-house-quater-4-work\\start-hackthons\\hackathon_0_part_1\\AI_Employee_Vault\\mcp_servers\\facebook_mcp\\index.js"
      ],
      "env": {
        "FACEBOOK_PAGE_ID": "your_page_id",
        "FACEBOOK_ACCESS_TOKEN": "your_access_token"
      }
    }
  }
}
```

## Step 4: Verify MCP Server

Test the Facebook MCP server directly:

```bash
cd mcp_servers/facebook_mcp
node index.js
```

You should see:
```
[INFO] Starting Facebook/Instagram MCP Server...
[INFO] Facebook/Instagram MCP Server running on stdio
[INFO] Facebook connection: healthy
```

## Available Facebook MCP Tools

Once configured, Qwen Code can use these tools:

| Tool | Description |
|------|-------------|
| `create_facebook_post` | Create posts (draft or published) |
| `get_facebook_posts` | List recent page posts |
| `get_facebook_engagement` | Get engagement analytics |
| `create_instagram_post` | Post to Instagram Business |
| `get_instagram_media` | List Instagram posts |
| `get_instagram_insights` | Get Instagram analytics |
| `health_check` | Check connection status |

## Example Usage

After configuration, you can ask Qwen Code:

```
Use the facebook_mcp to create a post saying "Hello from AI Employee!"
```

Or:

```
Check my Facebook engagement for the last 7 days
```

## Troubleshooting

### MCP Server Not Starting

1. Check Node.js version: `node --version` (should be v18+)
2. Verify dependencies: `cd mcp_servers/facebook_mcp && npm install`
3. Check `.env` file exists with valid credentials

### Facebook API Errors

1. **Token expired**: Regenerate long-lived token at Graph API Explorer
2. **Permissions error**: Ensure app has `pages_manage_posts` permission
3. **Page not found**: Verify `FACEBOOK_PAGE_ID` is correct

### Qwen Code Not Recognizing MCP

1. Restart Qwen Code after editing `mcp.json`
2. Check config file syntax (valid JSON)
3. Use absolute paths in `args` array

## Additional Resources

- [Facebook Graph API Docs](https://developers.facebook.com/docs/graph-api)
- [MCP Specification](https://modelcontextprotocol.io)
- [Qwen Code Documentation](https://docs.qwen.ai)

## Security Notes

- **Never commit `.env` files** - they contain secrets
- `.env` files are already in `.gitignore`
- Store tokens securely, rotate periodically
- Use draft posts (`published: false`) for approval workflow
