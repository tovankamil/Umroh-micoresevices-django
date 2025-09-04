FROM docker.elastic.co/logstash/logstash:8.5.0

# Install vim dan netcat
USER root
RUN apt-get update && \
    apt-get install -y vim netcat-openbsd && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
USER logstash