# Bot state on the employee's user form

When someone installs the HR app (`hr`), install the chat assistant bot (`chat_bot`) along with it, so the employee's
user form can show the notification settings and the bot's state for that person.

`install` keeps its arguments and return value.

Please add:

- `employee_user_form(db, employee_id)`: returns a dict with `name`, `email`, `job`, `notifications` and `bot_state` for
  that employee.
