#!/usr/bin/python3
import json
import os
import re
import shlex
import sys

AWS_WORD = re.compile(r"(^|[^\w.\-])aws([^\w.\-]|$)")
READ_PREFIXES = ("describe-", "list-", "get-", "head-", "batch-get-", "search-", "lookup-", "filter-")
READ_OPS = {"scan", "query", "tail", "wait", "help"}
EXTRA_OPS = {("logs", "start-query")}
SPECIAL_SERVICES = {
    "s3": {"ls", "help"},
    "configure": {"list", "get", "list-profiles", "help"},
}
VALUE_OPTS = {
    "--profile", "--region", "--output", "--endpoint-url", "--query", "--color",
    "--ca-bundle", "--cli-read-timeout", "--cli-connect-timeout", "--cli-binary-format",
}
FLAG_OPTS = {"--debug", "--no-verify-ssl", "--no-paginate", "--no-sign-request", "--no-cli-pager"}
WRAPPERS = {
    "sudo", "env", "command", "exec", "time", "nohup", "nice", "timeout", "xargs",
    "stdbuf", "watch", "doas", "aws-vault", "ssh",
}
SHELL_KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "}"}
SEPARATOR = re.compile(r"^[();<>|&]+$")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
ASK_USER = (
    "Do not retry or work around this. If it is required to continue the task, stop and ask "
    "the user to run it manually in their own terminal, showing the exact command and why."
)


class Blocked(Exception):
    pass


def deny(message):
    print(f"Blocked by aws-readonly hook: {message} {ASK_USER}", file=sys.stderr)
    sys.exit(2)


def check_aws(args):
    command = " ".join(["aws", *args])
    positionals = []
    version = False
    i = 0
    while i < len(args) and len(positionals) < 2:
        arg = args[i]
        if arg.startswith("-"):
            name = arg.split("=", 1)[0]
            if name in VALUE_OPTS:
                i += 1 if "=" in arg else 2
                continue
            if name in FLAG_OPTS or arg == "--version":
                version = version or arg == "--version"
                i += 1
                continue
            raise Blocked(command)
        positionals.append(arg)
        i += 1
    if not positionals:
        if version:
            return
        raise Blocked(command)
    service = positionals[0]
    if service == "help":
        return
    if len(positionals) < 2:
        raise Blocked(command)
    op = positionals[1]
    if service in SPECIAL_SERVICES:
        allowed = op in SPECIAL_SERVICES[service]
    else:
        allowed = op.startswith(READ_PREFIXES) or op in READ_OPS or (service, op) in EXTRA_OPS
    if not allowed:
        raise Blocked(command)


def split_segments(command):
    text = command.replace("\\\n", " ").replace("`", " ; ").replace("\n", " ; ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    segments = [[]]
    for token in lexer:
        if SEPARATOR.match(token):
            segments.append([])
        else:
            segments[-1].append(token)
    return [s for s in segments if s]


def check_segment(tokens):
    i = 0
    while i < len(tokens) and (ASSIGNMENT.match(tokens[i]) or tokens[i] in SHELL_KEYWORDS):
        i += 1
    if i == len(tokens):
        return
    head = os.path.basename(tokens[i])
    if head == "aws":
        check_aws(tokens[i + 1:])
    elif head == "command" and tokens[i + 1:i + 2] in (["-v"], ["-V"]):
        return
    elif head in WRAPPERS:
        for j in range(i + 1, len(tokens)):
            if os.path.basename(tokens[j]) == "aws":
                check_aws(tokens[j + 1:])
                break


def check_command(command):
    try:
        segments = split_segments(command)
    except ValueError:
        if AWS_WORD.search(command):
            raise Blocked(command)
        return
    for tokens in segments:
        check_segment(tokens)
        for token in tokens:
            if any(c.isspace() for c in token) and AWS_WORD.search(token):
                check_command(token)


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
        tool = data.get("tool_name", "")
        if tool.startswith("mcp__aws-mcp__"):
            deny(f"`{tool}` is disabled. Use read-only aws CLI commands via Bash instead.")
        if tool in ("Bash", "Monitor"):
            check_command(data.get("tool_input", {}).get("command", ""))
    except Blocked as e:
        deny(f"`{e}` is not a read-only AWS operation.")
    except Exception:
        if AWS_WORD.search(raw):
            deny("could not check a command that mentions aws.")
    sys.exit(0)


main()
