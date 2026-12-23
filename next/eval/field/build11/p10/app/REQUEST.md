We keep a test gateway set up next to our real one, and each should only be live where it belongs. Give every payment method an environment setting (test or production) that I choose on the payment method form, so a method is only active in the matching environment.

Add `active_payment_methods(db, environment)` returning the names of the active methods for that environment, and have the form and `save_payment_method` handle an `environment` value.
