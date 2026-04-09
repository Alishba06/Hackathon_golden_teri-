/**
 * Facebook/Instagram MCP Server
 *
 * Provides Model Context Protocol interface for Facebook Pages and Instagram Business.
 * Implements Facebook Graph API v18.0+.
 *
 * Capabilities:
 * - create_facebook_post: Create posts on Facebook Page (draft or published)
 * - get_facebook_posts: List page posts with engagement
 * - get_facebook_engagement: Get engagement summary and analytics
 * - create_instagram_post: Create and publish Instagram posts
 * - get_instagram_media: List Instagram media posts
 * - get_instagram_insights: Get Instagram analytics
 * - health_check: Check Facebook/Instagram connection status
 *
 * Usage:
 *   npx @modelcontextprotocol/server-facebook
 *
 * Or with Claude Code MCP configuration:
 *   {
 *     "name": "facebook",
 *     "command": "node",
 *     "args": ["/path/to/facebook_mcp/index.js"],
 *     "env": {
 *       "FACEBOOK_PAGE_ID": "your_page_id",
 *       "FACEBOOK_ACCESS_TOKEN": "your_token"
 *     }
 *   }
 */

import { McpServer } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';
import dotenv from 'dotenv';
import { FacebookClient } from './facebook_client.js';

// Load environment variables
dotenv.config();

// Logger utility
const logger = {
  info: (...args) => console.error('[INFO]', ...args),
  warn: (...args) => console.error('[WARN]', ...args),
  error: (...args) => console.error('[ERROR]', ...args),
  debug: (...args) => console.error('[DEBUG]', ...args)
};

// Initialize Facebook client
const facebookClient = new FacebookClient({
  pageId: process.env.FACEBOOK_PAGE_ID,
  accessToken: process.env.FACEBOOK_ACCESS_TOKEN,
  instagramAccountId: process.env.INSTAGRAM_ACCOUNT_ID,
  apiVersion: process.env.FACEBOOK_API_VERSION || 'v18.0',
  logger
});

// Create MCP server
const server = new McpServer({
  name: 'facebook-mcp',
  version: '1.0.0',
  description: 'Facebook/Instagram integration for AI Employee - Gold Tier'
});

// Register tools

/**
 * Health check - verify Facebook connection
 */
server.tool(
  'health_check',
  'Check Facebook/Instagram connection health',
  {},
  async () => {
    try {
      const health = await facebookClient.healthCheck();
      return {
        content: [
          {
            type: 'text',
            text: `Facebook Health Status:\n${JSON.stringify(health, null, 2)}`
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
 * Create Facebook post
 */
server.tool(
  'create_facebook_post',
  'Create a post on Facebook Page. Can be published immediately or saved as draft.',
  {
    message: z.string().describe('Post message content'),
    link: z.string().optional().describe('Optional link to share'),
    picture: z.string().optional().describe('Optional image URL'),
    published: z.boolean().default(false).describe('Publish immediately (false = draft for approval)'),
    scheduledPublishTime: z.string().optional().describe('Schedule publish time (ISO 8601 format)')
  },
  async ({ message, link, picture, published, scheduledPublishTime }) => {
    try {
      const result = await facebookClient.createPost(message, {
        link,
        picture,
        published,
        scheduledPublishTime
      });

      const status = published ? '✅ Published' : '📝 Draft (requires approval)';
      
      return {
        content: [
          {
            type: 'text',
            text: `${status}\n` +
                  `Post ID: ${result.id}\n` +
                  `Message: ${message.substring(0, 100)}${message.length > 100 ? '...' : ''}\n` +
                  (link ? `Link: ${link}\n` : '') +
                  (picture ? `Image: ${picture}\n` : '') +
                  (scheduledPublishTime ? `Scheduled: ${scheduledPublishTime}\n` : '') +
                  (published ? '' : `\n⚠️ ACTION REQUIRED: This post is in draft status. ` +
                                   `Move the approval file to /Approved to publish.`)
          }
        ],
        metadata: {
          postId: result.id,
          requiresApproval: !published,
          published
        }
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error creating Facebook post: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get Facebook posts
 */
server.tool(
  'get_facebook_posts',
  'Get recent posts from Facebook Page',
  {
    limit: z.number().default(10).describe('Maximum number of posts to return'),
    since: z.string().optional().describe('Start date (YYYY-MM-DD)'),
    until: z.string().optional().describe('End date (YYYY-MM-DD)')
  },
  async ({ limit, since, until }) => {
    try {
      const postsData = await facebookClient.getPosts({ limit, since, until });
      const posts = postsData.data || [];

      if (posts.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: 'No posts found for the specified period'
            }
          ]
        };
      }

      const formatted = posts.map(post => {
        const likes = post.likes?.summary?.total_count || 0;
        const comments = post.comments?.summary?.total_count || 0;
        const shares = post.shares?.count || 0;
        
        return `📍 ${post.id}\n` +
               `   Message: ${post.message?.substring(0, 80) || 'No text'}${post.message?.length > 80 ? '...' : ''}\n` +
               `   Created: ${post.created_time}\n` +
               `   Engagement: 👍 ${likes} | 💬 ${comments} | 🔄 ${shares}`;
      }).join('\n\n');

      return {
        content: [
          {
            type: 'text',
            text: `Recent Facebook Posts (${posts.length}):\n\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting Facebook posts: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get Facebook engagement summary
 */
server.tool(
  'get_facebook_engagement',
  'Get engagement summary and analytics for Facebook Page',
  {
    since: z.string().optional().describe('Start date (YYYY-MM-DD)'),
    until: z.string().optional().describe('End date (YYYY-MM-DD)')
  },
  async ({ since, until }) => {
    try {
      const summary = await facebookClient.getEngagementSummary({ since, until });

      return {
        content: [
          {
            type: 'text',
            text: `Facebook Engagement Summary\n` +
                  `Period: ${since || 'all time'} to ${until || 'now'}\n\n` +
                  `📊 Statistics:\n` +
                  `   Posts: ${summary.postCount}\n` +
                  `   Total Engagement: ${summary.totalEngagement}\n` +
                  `   👍 Likes: ${summary.totalLikes}\n` +
                  `   💬 Comments: ${summary.totalComments}\n` +
                  `   🔄 Shares: ${summary.totalShares}\n` +
                  `   Avg Engagement/Post: ${summary.avgEngagementPerPost}\n\n` +
                  `🏆 Top Performing Posts:\n` +
                  summary.topPosts.map((post, i) => 
                    `   ${i + 1}. "${post.message}" - ${post.engagement} engagements`
                  ).join('\n')
          }
        ],
        metadata: summary
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting engagement summary: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Create Instagram post
 */
server.tool(
  'create_instagram_post',
  'Create a post on Instagram Business account. Requires image URL.',
  {
    mediaUrl: z.string().describe('URL of the image to post'),
    caption: z.string().default('').describe('Instagram caption'),
    mediaType: z.string().default('IMAGE').describe('Media type: IMAGE or CAROUSEL')
  },
  async ({ mediaUrl, caption, mediaType }) => {
    try {
      if (!process.env.INSTAGRAM_ACCOUNT_ID) {
        return {
          content: [
            {
              type: 'text',
              text: '❌ Instagram Account ID not configured.\n' +
                    'Please set INSTAGRAM_ACCOUNT_ID in your .env file.'
            }
          ],
          isError: true
        };
      }

      const result = await facebookClient.createInstagramPost(mediaUrl, caption, mediaType);

      return {
        content: [
          {
            type: 'text',
            text: `✅ Instagram Post Created\n` +
                  `Post ID: ${result.id}\n` +
                  `Caption: ${caption.substring(0, 100)}${caption.length > 100 ? '...' : ''}\n` +
                  `Media URL: ${mediaUrl}\n` +
                  `Type: ${mediaType}`
          }
        ],
        metadata: {
          postId: result.id,
          platform: 'instagram'
        }
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error creating Instagram post: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get Instagram media
 */
server.tool(
  'get_instagram_media',
  'Get recent media posts from Instagram Business account',
  {
    limit: z.number().default(10).describe('Maximum number of posts to return'),
    since: z.string().optional().describe('Start date (YYYY-MM-DD)'),
    until: z.string().optional().describe('End date (YYYY-MM-DD)')
  },
  async ({ limit, since, until }) => {
    try {
      if (!process.env.INSTAGRAM_ACCOUNT_ID) {
        return {
          content: [
            {
              type: 'text',
              text: '❌ Instagram Account ID not configured.\n' +
                    'Please set INSTAGRAM_ACCOUNT_ID in your .env file.'
            }
          ],
          isError: true
        };
      }

      const mediaData = await facebookClient.getInstagramMedia({ limit, since, until });
      const media = mediaData.data || [];

      if (media.length === 0) {
        return {
          content: [
            {
              type: 'text',
              text: 'No Instagram media found for the specified period'
            }
          ]
        };
      }

      const formatted = media.map(item => {
        return `📸 ${item.id}\n` +
               `   Caption: ${item.caption?.substring(0, 80) || 'No caption'}${item.caption?.length > 80 ? '...' : ''}\n` +
               `   Posted: ${item.timestamp}\n` +
               `   Engagement: ❤️ ${item.like_count || 0} | 💬 ${item.comments_count || 0}\n` +
               `   Permalink: ${item.permalink}`;
      }).join('\n\n');

      return {
        content: [
          {
            type: 'text',
            text: `Recent Instagram Media (${media.length}):\n\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting Instagram media: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get Instagram insights
 */
server.tool(
  'get_instagram_insights',
  'Get Instagram Business account insights and analytics',
  {
    metric: z.string().default('impressions,reach,follower_count').describe('Metrics to fetch'),
    since: z.string().optional().describe('Start date (YYYY-MM-DD)'),
    until: z.string().optional().describe('End date (YYYY-MM-DD)')
  },
  async ({ metric, since, until }) => {
    try {
      if (!process.env.INSTAGRAM_ACCOUNT_ID) {
        return {
          content: [
            {
              type: 'text',
              text: '❌ Instagram Account ID not configured.\n' +
                    'Please set INSTAGRAM_ACCOUNT_ID in your .env file.'
            }
          ],
          isError: true
        };
      }

      const insights = await facebookClient.getInstagramInsights({ metric, since, until });

      const formatted = insights.data?.map(item => 
        `${item.name}: ${item.values?.[0]?.value || 'N/A'}`
      ).join('\n') || 'No insights data available';

      return {
        content: [
          {
            type: 'text',
            text: `Instagram Insights\n${formatted}`
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting Instagram insights: ${error.message}`
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Get Instagram engagement summary
 */
server.tool(
  'get_instagram_engagement',
  'Get engagement summary for Instagram Business account',
  {
    since: z.string().optional().describe('Start date (YYYY-MM-DD)'),
    until: z.string().optional().describe('End date (YYYY-MM-DD)')
  },
  async ({ since, until }) => {
    try {
      if (!process.env.INSTAGRAM_ACCOUNT_ID) {
        return {
          content: [
            {
              type: 'text',
              text: '❌ Instagram Account ID not configured.\n' +
                    'Please set INSTAGRAM_ACCOUNT_ID in your .env file.'
            }
          ],
          isError: true
        };
      }

      const summary = await facebookClient.getInstagramEngagementSummary({ since, until });

      return {
        content: [
          {
            type: 'text',
            text: `Instagram Engagement Summary\n` +
                  `Period: ${since || 'all time'} to ${until || 'now'}\n\n` +
                  `📊 Statistics:\n` +
                  `   Posts: ${summary.mediaCount}\n` +
                  `   Total Engagement: ${summary.totalEngagement}\n` +
                  `   ❤️ Likes: ${summary.totalLikes}\n` +
                  `   💬 Comments: ${summary.totalComments}\n` +
                  `   Avg Engagement/Post: ${summary.avgEngagementPerPost}`
          }
        ],
        metadata: summary
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error getting Instagram engagement summary: ${error.message}`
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
    logger.info('Starting Facebook/Instagram MCP Server...');
    
    const transport = new StdioServerTransport();
    await server.connect(transport);
    
    logger.info('Facebook/Instagram MCP Server running on stdio');
    
    // Test connection on startup
    try {
      const health = await facebookClient.healthCheck();
      logger.info(`Facebook connection: ${health.status}`);
    } catch (error) {
      logger.warn(`Could not connect to Facebook: ${error.message}`);
      logger.warn('Server will continue but Facebook operations will fail until connection is established');
    }
  } catch (error) {
    logger.error('Failed to start server:', error);
    process.exit(1);
  }
}

main();
