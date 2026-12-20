.PHONY: test run docker-build docker-run
test:
	python3 -m unittest discover -s tests -v
run:
	python3 app/main.py
docker-build:
	docker build -t cicd-health-monitor .
docker-run:
	docker run --rm -p 8000:8000 cicd-health-monitor
