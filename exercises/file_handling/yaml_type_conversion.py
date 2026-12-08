import yaml


yaml_content = """
enabled: true
disabled: false

answer_yes: yes
answer_no: no

switch_on: on
switch_off: off

build_number: 0123
test_id: 001

release_date: 2026-12-08

empty_value:
null_value: null
tilde_value: ~

quoted_yes: "yes"
quoted_on: "on"
quoted_number: "0123"
quoted_date: "2026-12-08"
quoted_null: "null"
"""

configuration = yaml.safe_load(yaml_content)

print("--- Implicit YAML Type Conversion ---")

for key, value in configuration.items():
    print(f"{key:<20} {str(value):<15} {type(value).__name__}")