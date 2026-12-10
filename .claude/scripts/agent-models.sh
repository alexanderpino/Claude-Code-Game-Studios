#!/usr/bin/env bash
# agent-models.sh — keep each agent's `model:` and `effort:` equal to
# .claude/agent-models.yaml, the one table that sets them (fix plan AM38), and,
# where the project sets them, its own overrides and `maxTurns:` from the
# `agent_models:` block of project.yaml (fix plan AM45).
#
# Claude Code reads a subagent's model and effort only from its frontmatter, so
# the table is copied into every .claude/agents/*.md file. `check` reports where
# a file and the table differ; `sync` writes the table's values.
#
# OBSERVATIONS, NOT A VERDICT (CLAUDE.md, "Helpers in .claude/scripts/"): `check`
# lists differences and grammar errors; which tier a role should have is the
# table's, decided by people.
#
# WRITES only under `sync`, and only the `model:` line of each agent's
# frontmatter, the `effort:` line directly after it and, when project.yaml sets
# max_turns, the `maxTurns:` line (replaced where it stands, else added after
# the model and effort lines). Body lines, other frontmatter lines and each
# file's line endings stay as they are.
#
# Usage: bash .claude/scripts/agent-models.sh check [--root DIR]
#        bash .claude/scripts/agent-models.sh sync [--dry-run] [--root DIR]
#   check       exit 0 when every agent matches the table; exit 1 and print one
#               line per difference or table error
#   sync        write the table's values into the agents; --dry-run prints the
#               agents it would change and writes nothing
#   --root DIR  the project; defaults to the repo this script is in
#   -h, --help  this text
#
# Table grammar (one line-based reader, below; yaml-get.awk reads one scalar
# per call and merges repeated keys, so it cannot report a duplicate):
#   top-level keys `tiers:`, `agents:` and `overrides:` only
#   tiers at two spaces, each with `model:`, `effort:` and optionally
#   `optional: true` at four; the tiers in file order are the escalation ladder
#   and must rise strictly; only the last may be optional
#   agents and overrides as `name: tier` at two spaces; `session` (only under
#   overrides) means `model: inherit` and no `effort:` line
#   a trailing ` # comment` is allowed; tabs, duplicate keys and flow forms
#   ({...} or [...]) are errors
#
# The project's block in project.yaml (optional; a copy of the toolkit never
# overwrites project.yaml, so a project's own values survive an update):
#   agent_models:
#     overrides:          # `agent: tier` or `agent: session`; wins over the
#       sound-designer: session   # table's own overrides
#     max_turns:          # absent: every `maxTurns:` line is left as it is
#       with-bash: 400    # roles that may run Bash: a `tools:` line naming
#       without-bash: 120 # Bash, or no `tools:` line, and no Bash disallowed
#       lead-programmer: 600      # one role; wins over its class
#   Same grammar as the table, at two and four spaces; only `overrides:` and
#   `max_turns:` inside the block; a max_turns value is a positive integer.
#   Lines outside the block are not read.
#
# Output of check: `agent<TAB>field<TAB>table<TAB>file` per difference,
# `table<TAB>error<TAB><message>` per table error and
# `project<TAB>error<TAB><message>` per error in project.yaml's block.
set -u

usage() { sed -n '2,/^set -u/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }

cmd="${1:-}"
[ $# -gt 0 ] && shift
root=""
dry=0
while [ $# -gt 0 ]; do
  case "$1" in
    --root)
      if [ $# -lt 2 ] || [ -z "$2" ]; then echo "agent-models.sh: --root needs a directory" >&2; exit 2; fi
      root="$2"; shift 2 ;;
    --dry-run) dry=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "agent-models.sh: unknown argument: $1" >&2; exit 2 ;;
  esac
done
case "$cmd" in
  check|sync) ;;
  -h|--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac
if [ -z "$root" ]; then
  root="$(cd "$(dirname "$0")/../.." && pwd)"
fi
table="$root/.claude/agent-models.yaml"
project="$root/project.yaml"
agents_dir="$root/.claude/agents"
if [ ! -f "$table" ]; then
  printf 'table\terror\t%s does not exist\n' ".claude/agent-models.yaml"
  exit 1
fi

# The agent files, one name per line.
agent_files="$(for f in "$agents_dir"/*.md; do [ -f "$f" ] && basename "$f" .md; done)"

# Read the table and project.yaml's block. Prints `E<TAB>message` per table error,
# `P<TAB>message` per project error, and per agent
# `X<TAB>agent<TAB>model<TAB>effort<TAB>turns<TAB>bash-turns<TAB>other-turns`
# (effort `-` for session; a turns field `-` when the project sets none).
resolved="$(printf '%s\n' "$agent_files" | AGENT_MODELS_TABLE="$table" AGENT_MODELS_PROJECT="$project" awk '
function err(m) { print "E\t" m; bad = 1 }
function perr(m) { print "P\t" m; bad = 1 }
BEGIN {
  split("haiku sonnet opus fable", m); for (i in m) mrank[m[i]] = i
  split("low medium high xhigh max", e); for (i in e) erank[e[i]] = i
  # The path comes through the environment: `awk -v` would read the
  # backslashes of a Windows path as escapes.
  table = ENVIRON["AGENT_MODELS_TABLE"]
  ntiers = 0; section = ""; current = ""
  while ((rc = (getline line < table)) > 0) {
    n++
    sub(/\r$/, "", line)
    if (line ~ /\t/) { err("line " n ": tab"); continue }
    if (line ~ /^[ ]*$/ || line ~ /^[ ]*#/) continue
    c = index(line, " #"); if (c > 0) line = substr(line, 1, c - 1)
    sub(/[ ]+$/, "", line)
    if (line ~ /^[^ ]/) {
      if (line !~ /^[a-z_]+:$/) { err("line " n ": top-level key with a value or flow form"); continue }
      key = substr(line, 1, length(line) - 1)
      if (key != "tiers" && key != "agents" && key != "overrides") err("line " n ": unknown top-level key " key)
      if (key in seentop) err("line " n ": duplicate key " key)
      seentop[key] = 1; section = key; current = ""; continue
    }
    if (line ~ /^  [a-z0-9][a-z0-9-]*:$/ && section == "tiers") {
      current = substr(line, 3, length(line) - 3)
      if (current in tiermodel || current in seentier) err("line " n ": duplicate key " current)
      seentier[current] = 1; order[++ntiers] = current; continue
    }
    if (line ~ /^  [a-z0-9][a-z0-9-]*: [^ ]+$/ && (section == "agents" || section == "overrides")) {
      split(substr(line, 3), kv, ": ")
      if (kv[2] ~ /^[{[]/) err("line " n ": flow form")
      if (section == "agents") {
        if (kv[1] in agent) err("line " n ": duplicate key " kv[1])
        agent[kv[1]] = kv[2]
      } else {
        if (kv[1] in override) err("line " n ": duplicate key " kv[1])
        override[kv[1]] = kv[2]
      }
      continue
    }
    if (line ~ /^    [a-z]+: [^ ]+$/ && section == "tiers" && current != "") {
      split(substr(line, 5), kv, ": ")
      f = kv[1]; v = kv[2]
      if (f != "model" && f != "effort" && f != "optional") err("line " n ": unknown tier field " f)
      if ((current SUBSEP f) in field) err("line " n ": duplicate key " f)
      if (v ~ /^[{[]/) err("line " n ": flow form")
      field[current SUBSEP f] = v; continue
    }
    t = line; sub(/^[ ]+/, "", t)
    err("line " n ": not in the grammar: " t)
  }
  if (rc < 0) err("cannot read " table)
  close(table)
  pfile = ENVIRON["AGENT_MODELS_PROJECT"]; inblock = 0; psec = ""; n = 0
  while ((rc = (getline line < pfile)) > 0) {
    n++
    sub(/\r$/, "", line)
    if (line ~ /^agent_models:/) {
      t = line; c = index(t, " #"); if (c > 0) t = substr(t, 1, c - 1); sub(/[ ]+$/, "", t)
      if (t != "agent_models:") perr("line " n ": agent_models with a value or flow form")
      inblock = 1; continue
    }
    if (!inblock) continue
    if (line ~ /^[^ \t#]/ && line !~ /^[ ]*$/) { inblock = 0; continue }
    if (line ~ /\t/) { perr("line " n ": tab"); continue }
    if (line ~ /^[ ]*$/ || line ~ /^[ ]*#/) continue
    c = index(line, " #"); if (c > 0) line = substr(line, 1, c - 1)
    sub(/[ ]+$/, "", line)
    if (line ~ /^  [a-z_]+:$/) {
      psec = substr(line, 3, length(line) - 3)
      if (psec != "overrides" && psec != "max_turns") perr("line " n ": unknown key under agent_models: " psec)
      if (psec in pseen) perr("line " n ": duplicate key " psec)
      pseen[psec] = 1; continue
    }
    if (line ~ /^    [a-z0-9][a-z0-9-]*: [^ ]+$/ && (psec == "overrides" || psec == "max_turns")) {
      split(substr(line, 5), kv, ": ")
      if (kv[2] ~ /^[{[]/) { perr("line " n ": flow form"); continue }
      if ((psec SUBSEP kv[1]) in pkey) perr("line " n ": duplicate key " kv[1])
      pkey[psec SUBSEP kv[1]] = 1
      if (psec == "overrides") poverride[kv[1]] = kv[2]
      else {
        if (kv[2] !~ /^[1-9][0-9]*$/) perr("line " n ": max_turns " kv[1] " is not a positive integer")
        pturns[kv[1]] = kv[2]
      }
      continue
    }
    t = line; sub(/^[ ]+/, "", t)
    perr("line " n ": not in the grammar: " t)
  }
  close(pfile)
  prevm = 0; preve = 0
  for (i = 1; i <= ntiers; i++) {
    t = order[i]; mo = field[t SUBSEP "model"]; ef = field[t SUBSEP "effort"]
    op = ((t SUBSEP "optional") in field) ? field[t SUBSEP "optional"] : "false"
    if (!(mo in mrank)) err("tier " t ": unknown model " mo)
    if (!(ef in erank)) err("tier " t ": unknown effort " ef)
    if (op != "true" && op != "false") err("tier " t ": optional must be true or false")
    if (op == "true" && i != ntiers) err("tier " t ": only the last tier may be optional")
    if ((mo in mrank) && (ef in erank)) {
      if (i > 1 && (mrank[mo] < prevm || (mrank[mo] == prevm && erank[ef] <= preve)))
        err("tier " t ": not above the tier before it")
      prevm = mrank[mo]; preve = erank[ef]
    }
    tiermodel[t] = mo; tiereffort[t] = ef
  }
  for (a in agent) {
    if (agent[a] == "session") err("agent " a ": session is allowed only under overrides")
    else if (!(agent[a] in tiermodel)) err("agent " a ": unknown tier " agent[a])
  }
  for (a in override) {
    if (override[a] != "session" && !(override[a] in tiermodel)) err("override " a ": unknown tier " override[a])
    if (!(a in agent)) err("override " a ": no such agent in agents")
  }
  for (a in poverride) {
    if (poverride[a] != "session" && !(poverride[a] in tiermodel)) perr("override " a ": unknown tier " poverride[a])
    if (!(a in agent)) perr("override " a ": no such agent in agents")
  }
  for (a in pturns) if (a != "with-bash" && a != "without-bash" && !(a in agent)) perr("max_turns " a ": no such agent in agents")
}
NF { file[$0] = 1; if (!($0 in agent)) err("agent " $0 ": file has no entry in the table") }
END {
  for (a in agent) if (!(a in file)) err("agent " a ": entry has no file under .claude/agents/")
  if (bad) exit 0
  wb = ("with-bash" in pturns) ? pturns["with-bash"] : "-"
  ob = ("without-bash" in pturns) ? pturns["without-bash"] : "-"
  for (a in agent) {
    t = (a in poverride) ? poverride[a] : (a in override) ? override[a] : agent[a]
    tn = (a in pturns) ? pturns[a] : "-"
    if (t == "session") print "X\t" a "\tinherit\t-\t" tn "\t" wb "\t" ob
    else print "X\t" a "\t" tiermodel[t] "\t" tiereffort[t] "\t" tn "\t" wb "\t" ob
  }
}')"

errors="$(printf '%s\n' "$resolved" | awk -F'\t' '$1 == "E" { print "table\terror\t" $2 } $1 == "P" { print "project\terror\t" $2 }')"
if [ -n "$errors" ]; then
  printf '%s\n' "$errors" | sort
  exit 1
fi

# What a frontmatter carries: `model<TAB>effort<TAB>maxTurns<TAB>bash` (`-` when
# absent; bash is `yes` when the role may run Bash, as max_turns reads it).
read_front() {
  awk '
    { sub(/\r$/, "") }
    /^---[ ]*$/ { dashes++; if (dashes == 2) exit; next }
    dashes == 1 && /^model:/ && model == "" { v = $0; sub(/^model:[ ]*/, "", v); gsub(/["'\'']/, "", v); model = v }
    dashes == 1 && /^effort:/ && effort == "" { v = $0; sub(/^effort:[ ]*/, "", v); gsub(/["'\'']/, "", v); effort = v }
    dashes == 1 && /^maxTurns:/ && turns == "" { v = $0; sub(/^maxTurns:[ ]*/, "", v); gsub(/["'\'']/, "", v); turns = v }
    dashes == 1 && /^tools:/ { tools = 1; if ($0 ~ /(^|[^A-Za-z])Bash([^A-Za-z]|$)/) toolbash = 1 }
    dashes == 1 && /^disallowedTools:/ && $0 ~ /(^|[^A-Za-z])Bash([^A-Za-z]|$)/ { denied = 1 }
    END {
      bash = (!denied && (!tools || toolbash)) ? "yes" : "no"
      print (model == "" ? "-" : model) "\t" (effort == "" ? "-" : effort) "\t" (turns == "" ? "-" : turns) "\t" bash
    }
  ' "$1"
}

# Rewrite one file's frontmatter: the model line, then the effort line or none;
# with turns other than `-`, the maxTurns line where it stands, else after them.
write_front() {
  local file="$1" model="$2" effort="$3" turns="$4" has_turns="$5" tmp
  tmp="$(mktemp)"
  # BINMODE=3: gawk on Windows (Git Bash) otherwise drops each CR it reads and
  # writes, turning a CRLF file into LF; elsewhere the variable has no effect.
  awk -v model="$model" -v effort="$effort" -v turns="$turns" -v has_turns="$has_turns" '
    BEGIN { BINMODE = 3 }
    {
      line = $0; cr = ""
      if (line ~ /\r$/) { cr = "\r"; sub(/\r$/, "", line) }
      if (line ~ /^---[ ]*$/) { dashes++; print $0; next }
      if (dashes == 1 && line ~ /^effort:/) next
      if (dashes == 1 && line ~ /^maxTurns:/ && turns != "-") { print "maxTurns: " turns cr; next }
      if (dashes == 1 && line ~ /^model:/ && !done) {
        print "model: " model cr
        if (effort != "-") print "effort: " effort cr
        if (turns != "-" && has_turns == "-") print "maxTurns: " turns cr
        done = 1; next
      }
      print $0
    }
  ' "$file" > "$tmp"
  if cmp -s "$tmp" "$file"; then rm -f "$tmp"; return 1; fi
  cat "$tmp" > "$file"; rm -f "$tmp"; return 0
}

status=0
while IFS="$(printf '\t')" read -r kind agent model effort turns bash_turns other_turns; do
  [ "$kind" = "X" ] || continue
  file="$agents_dir/$agent.md"
  IFS="$(printf '\t')" read -r have_model have_effort have_turns have_bash <<FRONT
$(read_front "$file")
FRONT
  if [ "$turns" = "-" ]; then
    if [ "$have_bash" = "yes" ]; then turns="$bash_turns"; else turns="$other_turns"; fi
  fi
  want_turns="$turns"
  [ "$turns" = "-" ] && want_turns="$have_turns"
  if [ "$cmd" = "check" ]; then
    if [ "$have_model" != "$model" ]; then
      printf '%s\tmodel\t%s\t%s\n' "$agent" "$model" "$have_model"; status=1
    fi
    if [ "$have_effort" != "$effort" ]; then
      printf '%s\teffort\t%s\t%s\n' "$agent" "$effort" "$have_effort"; status=1
    fi
    if [ "$have_turns" != "$want_turns" ]; then
      printf '%s\tmaxTurns\t%s\t%s\n' "$agent" "$want_turns" "$have_turns"; status=1
    fi
  elif [ "$have_model" != "$model" ] || [ "$have_effort" != "$effort" ] || [ "$have_turns" != "$want_turns" ]; then
    if [ "$have_model" = "-" ]; then
      printf '%s\terror\tno model: line in the frontmatter; add one, then run sync\n' "$agent"
      status=1
    elif [ "$dry" = 1 ]; then
      printf '%s\twould change\t%s %s %s\t%s %s %s\n' "$agent" "$model" "$effort" "$want_turns" "$have_model" "$have_effort" "$have_turns"
    else
      write_front "$file" "$model" "$effort" "$turns" "$have_turns" && printf '%s\tchanged\t%s %s %s\n' "$agent" "$model" "$effort" "$want_turns"
    fi
  fi
done <<EOF
$(printf '%s\n' "$resolved" | sort)
EOF
exit "$status"
