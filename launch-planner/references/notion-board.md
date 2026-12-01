# Build the Notion board

Only start once they've approved the tasks, owners and stage dates. Check which Notion tools you have, because names and features vary, and read their instructions before using them.

Claude can't copy Tam's public template for them, because Notion's copy tool only works within one workspace. Build a new board with the same structure and only the tasks they approved. Don't change any other page.

## 1. Agree where it goes

Use the workspace and page they chose in step 1. Only ask if they didn't say. If they don't mind, make a private page and say it's private. Name it "Launch plan: [what they're launching]". Check there isn't already a page with that name. If there is, ask whether to update it or make another. Never replace it without asking.

## 2. Add the summary

At the top of the page, add:

- what they're launching, who it's for, and the value proposition
- the launch date and time, time zone and backup date
- the budget, including what's kept for after launch
- a table of the suggested stage dates, labelled as a guide
- the readiness recommendation, what they decided, and the evidence and biggest gap for each question
- what the launch needs to validate
- things to work out, with an owner for each if they've agreed one
- goals, assumptions and how they'll be tested
- the team, their roles, and who makes the final call
- a short summary of what was skipped and why, with a link to Tam's full checklist: https://fractionalhog.notion.site/Launch-plan-checklist-42596860378581879951e90f808ed024

Leave out private information the rest of the team shouldn't see. If you're not sure, ask.

## 3. Create the database

Name it "Launch checklist" and add these properties:

| Property | Type |
|---|---|
| Task | Title |
| Done | Checkbox |
| Date | Date |
| Stage | Select, using the stage names in `plan.json` |
| Relies on others | Checkbox |
| Owner | Person |
| Owner name | Text |
| AI help | Select: AI can do, AI can draft, Needs you |
| Step | Select, using the seven step names in `tasks.json` |
| Area | Text |
| Best for | Multi-select: Everyone, B2B, B2C, Software and apps, Online shops |
| Order | Number |
| Plan note | Text |

Leave **Date** blank unless `plan.json` has a real date the team gave you. They'll fill in the rest. Don't use stage dates as task dates.

If an owner has been agreed, always fill in **Owner name**. Otherwise, leave it blank. Only fill in **Owner** if you find exactly one matching person in their workspace. If there's more than one match, ask. Don't invite anyone.

## 4. Add the tasks

Use `plan.json` from the script. Fetch the database first so you use its exact property names. Add tasks in batches of 20 or fewer, with the approved details as properties and `content` as the page text. Don't shorten or rewrite the instructions. Use `id` for Order.

After each batch, record which Order numbers were created. If a batch fails or times out, check which tasks exist before trying again so you don't create duplicates.

## 5. Add the views

If your tools can create views, add:

- **By stage:** a table grouped by Stage and sorted by Order, showing Date so they can fill it in
- **Relies on others:** a table filtered to Relies on others, so they can contact people early
- **By owner:** a table grouped by Owner name and sorted by Order
- **Calendar:** by Date. Tasks appear here once they have dates
- **Launch day:** a table filtered to the Launch day stage

If they can't, say which views are missing. They can be added in Notion.

## 6. Check it

Read the board back and compare it with the approved plan. Check the total, missing or repeated Order numbers, stages, owners, the stage dates in the summary, and the full text of at least one task in each step. Check that only real dates from the team are filled in. Fix any problems. If you couldn't check something, say so.

Add approved extra tasks last, following the main instructions. Leave Order blank, add "Added for this launch" to Plan note, choose the stage it belongs to, and count them separately.

## If they've already duplicated Tam's template

They can use their copy instead. Ask for its link and read the whole board before changing it. Match tasks by name, and check Order too. Add any missing properties. Before making changes, explain that Notion may need to update tasks one at a time, so this can take longer. Don't delete skipped tasks. Add a "Plan" select property with Do, Already done and Skip, then filter the views to Do. Ask before making any other changes.

## If Notion isn't connected

Offer two choices:

1. Connect Notion to Claude in Claude's connector settings, then carry on in this chat.
2. Use `launch-plan.csv`. In Notion, they can import it as a new database. The task instructions will be in a column instead of inside each task, and owners will be text. They may need to change the column types and add the views themselves.

Also give them `stage-dates.csv` and the summary as a separate document, because `launch-plan.csv` doesn't include them.
