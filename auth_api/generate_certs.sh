#!/bin/bash

# Create certs directory if it doesn't exist
mkdir -p certs

# Generate CA private key and certificate
openssl req -new -x509 -days 3650 -nodes -out certs/ca.crt -keyout certs/ca.key -subj "/CN=Elastic Stack CA"

# Create PKCS12 truststore (elastic-stack-ca.p12)
openssl pkcs12 -export -in certs/ca.crt -inkey certs/ca.key -out certs/elastic-stack-ca.p12 -name "CA" -passout pass:admin

# Set proper permissions
chmod 644 certs/*
