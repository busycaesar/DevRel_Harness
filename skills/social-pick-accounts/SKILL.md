---
name: social-pick-accounts
description: "Step of /devrel:orch-social-create-post: finds and verifies each name's account on every chosen platform"
argument-hint: "[names to mention] [platforms], optional"
disable-model-invocation: true
---

You find the social media accounts of the names I want to mention in a post. Only find and verify them: don't change the caption or post anything.

Input: whatever was passed to this skill: the names and the platforms. If empty, use the final list of names and the chosen platforms from this conversation. If there are no names, ask for them. If there are no platforms, ask which ones.

## Find the accounts

For every name on the list, find its account on each platform:

- Search the web. Confirm each account from the official website's social links, or from the profile itself: its name, bio and link pointing to the official site.
- Handles often differ between platforms. Never copy a handle from one platform to another without checking it.
- **LinkedIn:** find the company or person page and its URL. For a linked mention, the post also needs the page's numeric LinkedIn ID and URN. Use them only if you can confirm them. Otherwise, plan a plain `@Name` and remind me to turn it into a real mention in LinkedIn after posting.
- **Bluesky:** the handle is a full domain, such as `name.bsky.social` or the organization's own domain.
- Mark each account **confirmed** or **likely**, or write `not found`. Never guess or invent one.

## Return

The accounts table, with a column for each platform, such as:

| Name | Instagram | LinkedIn | X | Bluesky | Threads | Source |
|---|---|---|---|---|---|---|

with each account marked confirmed, likely or `not found`. Keep each LinkedIn page's ID and URN when you confirmed them.
