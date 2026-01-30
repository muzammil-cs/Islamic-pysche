#!/bin/sh

if [ "$DATABASE" = "postgres" ]
then
    echo "Waiting for postgres..."
    python wait_for_db.py
    echo "PostgreSQL started"
fi

echo "Running migrations..."
python manage.py migrate

echo "Starting server..."
exec "$@"
