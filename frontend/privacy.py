"""The privacy policy, shown at ?page=privacy (Google sign-in needs a public link to it)."""

UPDATED = "28 November 2026"
CONTACT = "danielingerman1928@gmail.com"

POLICY = f"""
# Privacy policy

*GiftWise, last updated {UPDATED}*

GiftWise is a student project (EASS course, HIT). It helps you remember birthdays and
gift ideas for the people in your life.

### What we keep

- **When you sign in with Google:** your Google account id, so we can show you only your
  own list. Your name is shown on the page while you use it but is not stored. We do not
  get your password, contacts, email messages or anything else from your Google account.
- **What you type in:** the people you add (name, relationship, birthday, interests,
  things they dislike, budget, notes) and their gifts (title, price, status, reaction).

### What we do with it

Only show it back to you. We do not sell it, share it with anyone, or use it for ads.

### Usage statistics

We count how the app is used (for example "a gift was added") with PostHog. These events
carry a random id per visit and no names, birthdays, gift titles or other personal data.

### Where it is stored

The app runs on Streamlit Community Cloud and the data on Render (servers in the USA).

### Deleting your data

- **One person:** open them in People and click "Delete person". Their gifts go with them.
- **Everything:** click "Delete my data" at the bottom of any page and type DELETE. All
  your people and gifts are deleted at once, for good, and you are signed out. Nothing of
  yours is left with us.

For any question, email {CONTACT}.
"""
