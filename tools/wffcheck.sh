#!/bin/bash
V=/home/claude/watchface/third_party/wff/specification/validator
java -cp "/home/claude/vbuild/classes:$V/libs/*" com.samsung.watchface.DWFValidationApplication "$@"
