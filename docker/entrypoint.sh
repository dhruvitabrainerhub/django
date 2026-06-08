#!/bin/bash
set -e

ES_URL="${ELASTICSEARCH_URL:-http://elasticsearch:9200}"
echo "Waiting for Elasticsearch at ${ES_URL}..."

for i in $(seq 1 60); do
  if curl -fs "${ES_URL}" >/dev/null 2>&1; then
    echo "Elasticsearch is up."
    break
  fi
  if [ "$i" -eq 60 ]; then
    echo "Elasticsearch not reachable; continuing with database search fallback."
  fi
  sleep 2
done

python manage.py migrate --noinput

if curl -fs "${ES_URL}" >/dev/null 2>&1; then
  echo "Rebuilding Elasticsearch index..."
  python manage.py search_index --rebuild -f || echo "Index rebuild skipped."
fi

echo "Starting Django on http://0.0.0.0:8000"
exec python manage.py runserver 0.0.0.0:8000
