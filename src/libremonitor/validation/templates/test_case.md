## Test Case {{ id }}: {{ name }}

**Description:** {{ description }}

### Preconditions
{% for precondition in preconditions %}
- {{ precondition }}
{% endfor %}

### Test Steps
{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}

### Expected Results
{% for result in expected_results %}
- {{ result }}
{% endfor %}

### Actual Results
{% for result in actual_results %}
- {{ result }}
{% endfor %}

| Status | Executed By | Executed Date | Evidence |
|--------|-------------|---------------|----------|
| {{ status }} | {{ executed_by }} | {{ executed_at }} | {{ evidence_ref }} |
