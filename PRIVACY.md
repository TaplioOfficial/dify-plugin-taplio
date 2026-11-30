# Privacy Policy

This policy covers the **Taplio for LinkedIn** plugin for Dify, published by Taplio.

## What the plugin sends

When a Dify workflow, chatflow or agent runs one of the plugin's tools, the plugin sends a request to the Taplio API at `https://api.taplio.com/v1`. The request contains:

- the Taplio API key you saved in Dify, as a Bearer token;
- the tool's inputs, such as post or comment text, draft IDs, LinkedIn post URLs or URNs, LinkedIn usernames, search keywords, lead search filters, media URLs and date ranges;
- a header that tells Taplio the request comes from Dify.

The Taplio API returns data from your Taplio account and the LinkedIn account connected to it: drafts, posts, comments, likes, connection requests, analytics, inspiration posts and lead profiles (public LinkedIn profile data such as name, headline, company and country). Dify passes that data to the next step of your workflow or to your agent's model, as configured by you.

## What the plugin stores

The plugin itself does not store, log or cache any user data. It keeps no database and writes no files. Your API key is stored by Dify as an encrypted secret credential, under Dify's own data handling.

## Third parties

The plugin sends data only to Taplio. Taplio processes it under the Taplio privacy policy: https://taplio.com/our-privacy-policy. Actions you choose to run, such as publishing a post or sending a comment, a like or a connection request, are carried out by Taplio on LinkedIn under your name.

Where your Dify app sends tool results to a model provider or another service, that transfer is governed by your Dify configuration and those providers' policies.

## Retention and deletion

Data created through the plugin (drafts, scheduled posts, comment drafts, queued actions) lives in your Taplio account and can be deleted there. To revoke the plugin's access, regenerate your API key in Taplio under Settings > Integrations and remove the credential in Dify.

## Contact

Privacy questions: privacy@lempire.co
