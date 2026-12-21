# OpenSearch Log Retention (ISM)

Create an Index State Management (`ISM`) policy in OpenSearch so daily `logs-*` indices are automatically deleted after `14` days instead of filling disk and triggering `flood_stage` read-only locks.

## Create the `logs-retention-14d` Policy

Send the ISM policy definition to OpenSearch on `127.0.0.1:9200`:

Input:

```bash
curl -X PUT http://127.0.0.1:9200/_plugins/_ism/policies/logs-retention-14d \
  -H 'Content-Type: application/json' \
  -d '{
    "policy": {
      "description": "Auto-delete logs-* indices after 14d",
      "default_state": "hot",
      "states": [
        {
          "name": "hot",
          "actions": [],
          "transitions": [
            { "state_name": "delete", "conditions": { "min_index_age": "14d" } }
          ]
        },
        {
          "name": "delete",
          "actions": [ { "delete": {} } ],
          "transitions": []
        }
      ],
      "ism_template": [
        { "index_patterns": ["logs-*"], "priority": 100 }
      ]
    }
  }'
```

Output:

```json
{"_id":"logs-retention-14d","_version":1,"_primary_term":1,"_seq_no":0,"policy":{"policy":{"policy_id":"logs-retention-14d","description":"Auto-delete logs-* indices after 14d","last_updated_time":1797768095779,"schema_version":1,"error_notification":null,"default_state":"hot","states":[{"name":"hot","actions":[],"transitions":[{"state_name":"delete","conditions":{"min_index_age":"14d"}}]},{"name":"delete","actions":[{"retry":{"count":3,"backoff":"exponential","delay":"1m"},"delete":{}}],"transitions":[]}],"ism_template":[{"index_patterns":["logs-*"],"priority":100,"last_updated_time":1797768095779}]}}}
```

:::note

The `ism_template` above targets `logs-*` (`logs-host-*`). Indices created under `audit-log-*` remain untouched by `logs-retention-14d` unless you add `audit-log-*` or create a separate audit retention policy.

:::
