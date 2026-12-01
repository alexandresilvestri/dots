- No comments or docstrings, except where are extrictly necessary, and if is this case, get permission to add the comment.
- Memory: write the file when you learn the fact, not at session end. Triggers: something broke and you found why, an approach failed, I corrected you, I gave context the repo does not record.
- Memory: if a session ends with nothing saved, say "no memory written" and why.

- Chezmoi: never edit a chezmoi-managed file directly in its target path. Edit its source in ~/.local/share/chezmoi (find it with `chezmoi source-path <file>`), then `git add .`, `git commit` and `git push` from there, and run `chezmoi apply <file>`.
