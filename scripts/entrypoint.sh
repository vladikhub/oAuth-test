while ! nc -z db 5432; do
  echo "Waiting for PostgreSql to start..."
  sleep 1
done

server() {
  echo "Migrate..."
  python ./manage.py migrate --noinput

  echo "Collect static"
  python ./manage.py collectstatic --noinput

  echo "Run server..."
  gunicorn modules.core.wsgi:application --bind 0.0.0.0:8000 --workers 8 --timeout 600 --reload
}

$1
