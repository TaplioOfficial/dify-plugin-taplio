# Taplio for LinkedIn

**Author:** taplio
**Version:** 0.1.0
**Type:** tool
**Source repository:** https://github.com/TaplioOfficial/dify-plugin-taplio
**Contact:** support@taplio.com

[Taplio](https://taplio.com) helps creators and teams grow on LinkedIn. This plugin brings Taplio to Dify workflows, chatflows and agents: draft, schedule and publish LinkedIn posts, find posts and comments worth engaging with, queue likes, comments and connection requests, search the Taplio lead database and read account analytics.

## Setup

1. Sign in to [Taplio](https://app.taplio.com). The API is available on paid Taplio plans.
2. Open **Settings**, then the **Integrations** tab, and copy your API key.
3. In Dify, install **Taplio for LinkedIn** from the Marketplace, open **Tools**, select the plugin and click **Authorize**.
4. Paste the key in the **Taplio API key** field and save.

Dify checks the credential with a light read of your post drafts. Each key acts on the LinkedIn account connected to that Taplio user.

## Connection requirements

The plugin calls one fixed endpoint over HTTPS: `https://api.taplio.com/v1`, with the API key as a Bearer token. Your Dify instance needs outbound network access to `api.taplio.com`. No other host is contacted by the plugin.

## Tools

All actions that reach LinkedIn (publishing, likes, comments, connection requests) are queued by Taplio and sent on your account's schedule. Queued likes, comments and connection requests can be cancelled until they are sent.

| Area | Tools |
| --- | --- |
| Post drafts | Create Post Draft, Update Post Draft, Get Post Draft, List Post Drafts, Delete Post Draft, Attach Media to Post Draft |
| Posts | Schedule Post, Publish Post Now, Unschedule Post, Get Post, List Posts |
| Comments | Create Comment Draft, Update Comment Draft, Get Comment Draft, List Comment Drafts, Delete Comment Draft, Send Comment Draft, Cancel Queued Comment, List Posted Comments |
| Engagement | Find Posts to Comment On, List Curated Feeds, Find Comments to Reply To |
| Likes | Like Post or Comment, Get Like, Cancel Queued Like |
| Connections | Send Connection Request, Get Connection Request, List Connection Requests, Cancel Connection Request |
| Research | Search Inspiration Posts, Find Leads |
| Analytics | Get Account Analytics, Get Post Analytics |

Some tools need a specific Taplio plan:

- Scheduling and publishing: Starter or above.
- Comments, likes and engagement searches: Growth or above.
- Connection requests and lead search: Pro.

Inspiration searches and lead results count toward daily allowances that depend on your plan.

### Input notes

- **List tools** return `items`, `count` and `next_cursor`. Pass `next_cursor` back as **Cursor** to get the next page.
- **Find Leads** list filters (job titles, seniority, departments, industries, countries, company names) take several values separated by a semicolon (`;`), for example `Sales; Marketing`.
- **Analytics** dates use only the date part, such as `2026-11-30`; a full date and time is accepted and trimmed.
- **Schedule Post** takes an ISO 8601 date and time with a time zone, such as `2026-12-01T08:00:00Z`.

## Usage examples

- **Agent that prepares posts**: give an Agent the tools Search Inspiration Posts, Create Post Draft and List Post Drafts. Ask it to find what performs well on a topic and save three drafts in your voice. You review and schedule them in Taplio.
- **Weekly report workflow**: a scheduled workflow calls Get Account Analytics for the last 7 days and Get Post Analytics, then an LLM node summarizes the numbers for your team.
- **Reply assistant chatflow**: Find Comments to Reply To on your latest posts, let the LLM suggest answers, then Create Comment Draft for each one so you can send them from Taplio.
- **Lead research**: Find Leads with a job title, seniority and country, then pass the profiles to the rest of your workflow.

### Using the tools with agents

Review what you let an agent do. Publish Post Now, Send Comment Draft, Like Post or Comment and Send Connection Request act on your real LinkedIn account under your name. A safe default is to give agents the draft and read tools, and keep sending as a human step in Taplio.

## Taplio MCP server

Taplio also runs a remote MCP server at `https://mcp.taplio.com/` (OAuth sign-in with your Taplio account). Dify versions with MCP support can add it under **Tools > MCP** as an alternative to this plugin.

## Privacy

See [PRIVACY.md](PRIVACY.md). Privacy questions: privacy@lempire.co.

## Support

Questions and bug reports: support@taplio.com or an issue on the [source repository](https://github.com/TaplioOfficial/dify-plugin-taplio/issues).

## License

[MIT](LICENSE)
