/**
 * Simple test script to verify Facebook API connection
 * Run: node test_connection.js
 */

import dotenv from 'dotenv';
import { FacebookClient } from './facebook_client.js';

dotenv.config();

const logger = {
  info: (...args) => console.log('[INFO]', ...args),
  warn: (...args) => console.log('[WARN]', ...args),
  error: (...args) => console.log('[ERROR]', ...args),
  debug: (...args) => console.log('[DEBUG]', ...args)
};

async function testConnection() {
  console.log('=== Facebook API Connection Test ===\n');
  
  // Check environment variables
  console.log('Environment Variables:');
  console.log(`  FACEBOOK_PAGE_ID: ${process.env.FACEBOOK_PAGE_ID ? '✓ Set' : '✗ NOT SET'}`);
  console.log(`  FACEBOOK_ACCESS_TOKEN: ${process.env.FACEBOOK_ACCESS_TOKEN ? '✓ Set (' + process.env.FACEBOOK_ACCESS_TOKEN.substring(0, 20) + '...)' : '✗ NOT SET'}`);
  console.log(`  INSTAGRAM_ACCOUNT_ID: ${process.env.INSTAGRAM_ACCOUNT_ID ? '✓ Set' : '✗ NOT SET (Instagram disabled)'}`);
  console.log(`  FACEBOOK_API_VERSION: ${process.env.FACEBOOK_API_VERSION || 'v18.0 (default)'}`);
  console.log();

  const facebookClient = new FacebookClient({
    pageId: process.env.FACEBOOK_PAGE_ID,
    accessToken: process.env.FACEBOOK_ACCESS_TOKEN,
    instagramAccountId: process.env.INSTAGRAM_ACCOUNT_ID,
    apiVersion: process.env.FACEBOOK_API_VERSION || 'v18.0',
    logger
  });

  // Test health check
  console.log('Testing Facebook connection...\n');
  
  try {
    const health = await facebookClient.healthCheck();
    
    if (health.status === 'healthy') {
      console.log('✅ SUCCESS! Facebook connection is healthy.\n');
      console.log('Page Details:');
      console.log(`  Page ID: ${health.pageId}`);
      console.log(`  Page Name: ${health.pageName}`);
      console.log(`  Followers: ${health.followers || 'N/A'}`);
    } else {
      console.log('❌ FAILED! Facebook connection is unhealthy.\n');
      console.log(`Error: ${health.error}`);
    }
  } catch (error) {
    console.log('❌ ERROR during health check:\n');
    console.log(`  ${error.message}`);
    console.log('\nCommon issues:');
    console.log('  1. Invalid access token (may have expired)');
    console.log('  2. Wrong Page ID');
    console.log('  3. Network/firewall blocking Facebook API');
    console.log('  4. Missing permissions (pages_manage_posts, pages_read_engagement)');
  }

  console.log('\n=== Test Complete ===');
}

testConnection();
