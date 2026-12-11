# Config for jinjalint (public collection).
#
# jinjalint reads its config as a plain Python file (it execs the file), and
# it has no auto-discovery: the config must be passed explicitly with -c.
#
#     jinjalint -c scripts/jinjalint-config.py .
#
# jinjalint parses HTML documents with jinja tags and reports syntax errors
# and indentation problems. It does NOT look for undefined variables, and it
# only understands the ".html" extension.
#
# 4 - indentation step for nested HTML markup (jinja/python style).
indent_size = 4
