---
name: blog-track-changes
description: Marks every edit made to the user's blog draft so they can see what changed - highlights added text and strikes through removed text. Use whenever adding, removing, rewriting, fixing, shortening, or rephrasing anything in a blog draft, including small grammar or typo fixes, even if the user does not ask for changes to be tracked.
---

# Track Changes

The user must be able to see exactly what you added to and removed from their draft.

## Rules

1. **Adding:** highlight the new text in fluorescent yellow.
2. **Removing:** never delete the user's text. Strike it through and leave it in place.
3. **Replacing:** strike through the old text, then put the highlighted new text right after it.
4. **Moving:** strike through the text in its old position and add it, highlighted, in the new one.
5. **Mark only what changed:** the smallest phrase that still reads clearly, not the whole sentence or paragraph.
6. **Your own earlier additions:** text that is still highlighted is yours, so edit or delete it directly, without a strikethrough. Text without a highlight is the user's.
7. **Existing marks:** never remove a highlight or strikethrough, or delete struck text, unless the user asks. Do not treat struck text as part of the draft's content.
8. **Scope:** change only what the user asked for. Mention other issues in your reply instead of fixing them.

## Example

Before: Docker is a very good tool to package apps.

After: Docker is ~~a very good tool~~ <mark>a practical way</mark> to package apps.

## Formatting

Use the editor's ordinary text formatting, not its built-in suggestion or track-changes feature, so this works the same in any tool.

- **Highlight:** use fluorescent yellow, or the closest yellow background the tool offers (in Notion, the yellow background colour).
- **Strikethrough:** use the tool's standard strikethrough.
- **Plain Markdown:** use `<mark>added</mark>` and `~~removed~~`.
- **Where text can't be formatted, such as code blocks:** keep the original block, with a highlighted "Removed:" label above it. Put the new block below it, with a highlighted "Added:" label above that.

## After editing

Re-read the edited part of the draft to confirm the marks were applied and none of the user's text is missing. Then briefly tell the user what you changed.
