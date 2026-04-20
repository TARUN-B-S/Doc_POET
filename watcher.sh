#!/bin/bash

INBOX="/data/Doc_POET/Inbox"
Doc_POET="./poet.py"
PYTHON="/tools/pyenv/versions/auto_env/bin/python3.14"

inotifywait -m "$INBOX" -e close_write |
  while read dir event file; do
    case "$file" in *.pdf)
      echo 'watcher detected $file'
      "$PYTHON" "$Doc_POET" "$dir$file"
      ;;
    *)
      echo "watcher ignored $file"
      ;;
    esac
  done
