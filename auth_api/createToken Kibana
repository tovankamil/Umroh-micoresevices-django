#!/bin/bash
set -e

ES_URL="http://localhost:9200"
ES_USER="elastic"
ES_PASS="changeme"

echo " ~Q Membuat Service Account Token untuk Kibana..."
KIBANA_TOKEN=$(docker exec $(docker ps -qf "ancestor=elasticsearch:8.11.0") \
  bin/elasticsearch-service-tokens create elastic/kibana default)

echo "✅ Kibana Token:"
echo "$KIBANA_TOKEN"
echo

echo " ~Q Membuat API Key untuk Logstash..."
curl -u $ES_USER:$ES_PASS -X POST "$ES_URL/_security/api_key" \
  -H 'Content-Type: application/json' -d '{
    "name": "logstash-api-key",
    "role_descriptors": {
      "logstash_writer": {
        "cluster": ["monitor","manage_index_templates","manage_ilm"],
        "index": [
          { "names": ["*"], "privileges": ["write","create","create_index","manage","manage_ilm"] }
        ]
      }
    }
  }'

echo
echo " ~Q Membuat API Key untuk APM..."
curl -u $ES_USER:$ES_PASS -X POST "$ES_URL/_security/api_key" \
  -H 'Content-Type: application/json' -d '{
    "name": "apm-api-key",
    "role_descriptors": {
      "apm_writer": {
        "cluster": ["monitor"],
        "index": [
          { "names": ["apm-*"], "privileges": ["create_doc"] }
