"""The privacy policy, shown at ?page=privacy (Google sign-in needs a public link to it)."""

UPDATED = "5 December 2026"
CONTACT = "danielingerman1928@gmail.com"

POLICY = f"""
# Privacy policy

*GiftWise, last updated {UPDATED}*

GiftWise is a student project (EASS course, HIT). It helps you remember birthdays and
gift ideas for the people in your life.

### What we keep

- **When you sign in with Google:** your Google account id, email address and name, and
  when you first and last used GiftWise. The id shows you only your own list; the email and
  name let us (the people running GiftWise) tell users apart and answer you if you write to
  us. We do not get your password, contacts, email messages or anything else from your
  Google account, and we never email you.
- **What you type in:** the people you add (name, relationship, birthday, interests,
  things they dislike, budget, notes) and their gifts (title, price, status, reaction).
- **If you turn on phone notifications:** for each phone, the push address your phone's
  browser gives us (a long web address plus two encryption keys). It holds no name, email
  or phone number. We use it only to send that phone your birthday reminders (on Sundays,
  on the 1st of the month and the day before a birthday), and we remember which reminders
  were already sent so you never get one twice.

### What we do with it

Only show it back to you. We do not sell it or use it for ads, and we share it with nobody,
except for the AI gift ideas below.

### AI gift ideas

When you click "Suggest gifts", GiftWise sends an AI model only what the ideas need: the
person's relationship to you, their age, interests, dislikes, your budget, and the titles
of past gifts with how they were received. Never their name, birthday, notes, or anything
about you. The answer is shown to you and saved only if you click "Save to their list".

On the live site the model is Google Gemini, on its free plan. On that plan **Google may
use what is sent to improve its products**, and people at Google may read it. So the data
above is all that leaves GiftWise; if you prefer, simply don't use "Suggest gifts". Each
user can ask for a limited number of suggestions a day.

### Usage statistics

We count how the app is used (for example "a gift was added") with PostHog. These events
carry a random id per visit and no names, birthdays, gift titles or other personal data.

### Where it is stored

The app runs on Streamlit Community Cloud, the server and the AI helper on Render, and the
data in a Neon database (all in the USA).

### Deleting your data

- **One person:** open them in People and click "Delete person". Their gifts go with them.
- **Phone notifications:** in Calendar, click "Turn off on all my phones". You can also
  block notifications for GiftWise in your phone's settings.
- **Everything:** click "Delete my data" at the bottom of any page and type DELETE. Your
  account details, people, gifts and phone notifications are all deleted at once, for good,
  and you are signed out. Nothing of yours is left with us.

For any question, email {CONTACT}.
"""
