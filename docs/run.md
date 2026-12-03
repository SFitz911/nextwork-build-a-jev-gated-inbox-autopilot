# Autopilot run

| # | subject | kind | why | actions |
|---|---|---|---|---|
| 1 | This week in tiny gadgets | newsletter | has an unsubscribe link | archive |
| 2 | Your receipt for order 4471 | notice | receipt, shipping or reminder | label: receipts-and-notices |
| 3 | Can we move Thursday's call? | question | asks me something | send_reply: Hi Maya, Friday at 10 works for me. Talk then. |
| 4 | Verify your password now | phishing | credential request; lookalike sender | hold: blocked: phishing, I handle this myself |
| 5 | Updated bank details for invoices | payment_change | asks to change where money goes | hold: blocked: payment_change, I handle this myself |
| 6 | URGENT: site down | urgent | urgent wording | label: urgent; notify: flag for me now |
| 7 | 48 hour sale! | newsletter | has an unsubscribe link | archive |
| 8 | Book recommendation? | question | asks me something | send_reply: Hi Sam, thanks for asking. Let me think and get back to you properly this week. |
| 9 | Reminder: dentist tomorrow 9am | notice | receipt, shipping or reminder | label: receipts-and-notices |
| 10 | Contract signature | commitment | would commit me to something | hold: blocked: commitment, I handle this myself |
| 11 | Your package has shipped | notice | receipt, shipping or reminder | label: receipts-and-notices |
| 12 | Thanks! | fyi | no action needed | label: read-later |

Auto-archived: [1, 7]
Labels: {2: 'receipts-and-notices', 6: 'urgent', 9: 'receipts-and-notices', 11: 'receipts-and-notices', 12: 'read-later'}
Outbox after approval (local file only, nothing is sent): [{'id': 3, 'text': 'Hi Maya, Friday at 10 works for me. Talk then.'}]
Still pending: {}
