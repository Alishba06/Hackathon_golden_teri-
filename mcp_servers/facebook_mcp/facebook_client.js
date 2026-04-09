/**
 * Facebook/Instagram Graph API Client
 * Implements Facebook Graph API for Pages and Instagram Business
 * Reference: https://developers.facebook.com/docs/graph-api
 */

import axios from 'axios';

export class FacebookClient {
  constructor(config) {
    this.pageId = config.pageId;
    this.accessToken = config.accessToken;
    this.instagramAccountId = config.instagramAccountId;
    this.apiVersion = config.apiVersion || 'v18.0';
    this.baseUrl = `https://graph.facebook.com/${this.apiVersion}`;
    this.logger = config.logger || console;
  }

  /**
   * Make a GET request to Graph API
   */
  async get(endpoint, params = {}) {
    const url = `${this.baseUrl}/${endpoint}`;
    
    try {
      const response = await axios.get(url, {
        params: {
          access_token: this.accessToken,
          ...params
        }
      });
      return response.data;
    } catch (error) {
      this.logger.error(`Facebook API GET error (${endpoint}):`, error.response?.data || error.message);
      throw new Error(error.response?.data?.error?.message || error.message);
    }
  }

  /**
   * Make a POST request to Graph API
   */
  async post(endpoint, data = {}) {
    const url = `${this.baseUrl}/${endpoint}`;
    
    try {
      const response = await axios.post(url, {
        access_token: this.accessToken,
        ...data
      });
      return response.data;
    } catch (error) {
      this.logger.error(`Facebook API POST error (${endpoint}):`, error.response?.data || error.message);
      throw new Error(error.response?.data?.error?.message || error.message);
    }
  }

  /**
   * Make a DELETE request to Graph API
   */
  async delete(endpoint) {
    const url = `${this.baseUrl}/${endpoint}`;
    
    try {
      const response = await axios.delete(url, {
        params: { access_token: this.accessToken }
      });
      return response.data;
    } catch (error) {
      this.logger.error(`Facebook API DELETE error (${endpoint}):`, error.response?.data || error.message);
      throw new Error(error.response?.data?.error?.message || error.message);
    }
  }

  /**
   * Get page information
   */
  async getPageInfo() {
    return await this.get(this.pageId, {
      fields: 'id,name,username,about,followers_count,likes,website'
    });
  }

  /**
   * Create a post on Facebook Page
   */
  async createPost(message, options = {}) {
    const {
      link = null,
      picture = null,
      published = true,
      scheduledPublishTime = null
    } = options;

    const postData = {
      message,
      published
    };

    if (link) {
      postData.link = link;
    }

    if (picture) {
      postData.picture = picture;
    }

    if (scheduledPublishTime && !published) {
      postData.scheduled_publish_time = Math.floor(new Date(scheduledPublishTime).getTime() / 1000);
    }

    return await this.post(`${this.pageId}/feed`, postData);
  }

  /**
   * Get page posts
   */
  async getPosts(options = {}) {
    const {
      limit = 10,
      since = null,
      until = null
    } = options;

    const params = {
      fields: 'id,message,created_time,updated_time,likes.summary(true),comments.summary(true),shares',
      limit
    };

    if (since) {
      params.since = since;
    }

    if (until) {
      params.until = until;
    }

    return await this.get(`${this.pageId}/feed`, params);
  }

  /**
   * Get post engagement (likes, comments, shares)
   */
  async getPostEngagement(postId) {
    return await this.get(postId, {
      fields: 'id,message,created_time,likes.summary(true),comments.summary(true),shares'
    });
  }

  /**
   * Get comments on a post
   */
  async getComments(postId, options = {}) {
    const { limit = 10 } = options;

    return await this.get(`${postId}/comments`, {
      fields: 'id,from,message,created_time,like_count',
      limit
    });
  }

  /**
   * Add comment to a post
   */
  async addComment(postId, message) {
    return await this.post(`${postId}/comments`, {
      message
    });
  }

  /**
   * Get page insights (analytics)
   */
  async getInsights(metrics = [], options = {}) {
    const defaultMetrics = [
      'page_impressions_unique',
      'page_engaged_users',
      'page_post_engagements',
      'page_likes',
      'page_follows'
    ];

    const metricsToFetch = metrics.length > 0 ? metrics : defaultMetrics;
    const { since, until } = options;

    const params = {
      metric: metricsToFetch.join(',')
    };

    if (since) {
      params.since = since;
    }

    if (until) {
      params.until = until;
    }

    return await this.get(`${this.pageId}/insights`, params);
  }

  /**
   * Get engagement summary for a period
   */
  async getEngagementSummary(options = {}) {
    const {
      since = null,
      until = null
    } = options;

    // Get posts for the period
    const postsData = await this.getPosts({ limit: 100, since, until });
    const posts = postsData.data || [];

    // Calculate totals
    let totalLikes = 0;
    let totalComments = 0;
    let totalShares = 0;
    let totalEngagement = 0;

    for (const post of posts) {
      const likes = post.likes?.summary?.total_count || 0;
      const comments = post.comments?.summary?.total_count || 0;
      const shares = post.shares?.count || 0;

      totalLikes += likes;
      totalComments += comments;
      totalShares += shares;
      totalEngagement += likes + comments + shares;
    }

    return {
      period: { since, until },
      postCount: posts.length,
      totalLikes,
      totalComments,
      totalShares,
      totalEngagement,
      avgEngagementPerPost: posts.length > 0 ? Math.round(totalEngagement / posts.length) : 0,
      topPosts: posts
        .map(post => ({
          id: post.id,
          message: post.message?.substring(0, 100) || 'No text',
          engagement: (post.likes?.summary?.total_count || 0) +
                     (post.comments?.summary?.total_count || 0) +
                     (post.shares?.count || 0)
        }))
        .sort((a, b) => b.engagement - a.engagement)
        .slice(0, 5)
    };
  }

  /**
   * Instagram: Create and publish a post
   */
  async createInstagramPost(mediaUrl, caption = '', mediaType = 'IMAGE') {
    if (!this.instagramAccountId) {
      throw new Error('Instagram Account ID not configured');
    }

    // Step 1: Create media container
    const containerData = {
      image_url: mediaUrl,
      caption: caption,
      media_type: mediaType
    };

    const containerResponse = await this.post(
      `${this.instagramAccountId}/media`,
      containerData
    );

    const creationId = containerResponse.id;

    // Step 2: Publish the media
    const publishResponse = await this.post(
      `${this.instagramAccountId}/media_publish`,
      { creation_id: creationId }
    );

    return publishResponse;
  }

  /**
   * Instagram: Get media posts
   */
  async getInstagramMedia(options = {}) {
    if (!this.instagramAccountId) {
      throw new Error('Instagram Account ID not configured');
    }

    const { limit = 10 } = options;

    return await this.get(`${this.instagramAccountId}/media`, {
      fields: 'id,caption,media_url,permalink,timestamp,like_count,comments_count',
      limit
    });
  }

  /**
   * Instagram: Get insights
   */
  async getInstagramInsights(options = {}) {
    if (!this.instagramAccountId) {
      throw new Error('Instagram Account ID not configured');
    }

    const { metric = 'impressions,reach,follower_count', since, until } = options;

    const params = { metric };
    if (since) params.since = since;
    if (until) params.until = until;

    return await this.get(`${this.instagramAccountId}/insights`, params);
  }

  /**
   * Instagram: Get engagement summary
   */
  async getInstagramEngagementSummary(options = {}) {
    if (!this.instagramAccountId) {
      throw new Error('Instagram Account ID not configured');
    }

    const { since, until } = options;

    // Get media
    const mediaData = await this.getInstagramMedia({ limit: 50 });
    const media = mediaData.data || [];

    let totalLikes = 0;
    let totalComments = 0;

    for (const item of media) {
      // Filter by date if specified
      if (since && new Date(item.timestamp) < new Date(since)) continue;
      if (until && new Date(item.timestamp) > new Date(until)) continue;

      totalLikes += item.like_count || 0;
      totalComments += item.comments_count || 0;
    }

    const filteredMedia = media.filter(item => {
      if (since && new Date(item.timestamp) < new Date(since)) return false;
      if (until && new Date(item.timestamp) > new Date(until)) return false;
      return true;
    });

    return {
      period: { since, until },
      mediaCount: filteredMedia.length,
      totalLikes,
      totalComments,
      totalEngagement: totalLikes + totalComments,
      avgEngagementPerPost: filteredMedia.length > 0 
        ? Math.round((totalLikes + totalComments) / filteredMedia.length) 
        : 0
    };
  }

  /**
   * Check connection health
   */
  async healthCheck() {
    try {
      const pageInfo = await this.getPageInfo();
      return {
        status: 'healthy',
        pageId: this.pageId,
        pageName: pageInfo.name,
        followers: pageInfo.followers_count
      };
    } catch (error) {
      return {
        status: 'unhealthy',
        error: error.message
      };
    }
  }
}
