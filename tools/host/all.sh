#!/bin/bash
# all.sh FOLDER [OPTION...]: `one.sh` for every probe project. Two at a time, and Humanizer alone, as its analyzers take 5 GB.
here=$(dirname "$(readlink -f "$0")"); W=$1; shift
printf '%s\n' polly money fusion saying brighter serilog lite mediatr csv npgsql json fluent automap | xargs -P ${J:-2} -I{} "$here/one.sh" {} "$W" "$@"
"$here/one.sh" human "$W" "$@"
