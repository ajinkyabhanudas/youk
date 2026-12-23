Connect our code repository to the chat: whenever somebody pushes commits to a branch, post a message in the team's commits channel with the branch name, who pushed and the list of commits.

The function is `handle_push(db, payload)`; it returns the id of the message posted in `messages`, or None. The payload is `{"repo": "web", "ref": "refs/heads/BRANCH", "pusher": "ann", "commits": [{"id": "...", "message": "..."}]}`.
