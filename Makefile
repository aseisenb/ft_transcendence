FILE=./docker-compose.yml

all : tls-gen build

build :
	docker compose -f $(FILE) build
	docker compose -f $(FILE) up -d

clean :
	docker compose -f $(FILE) down
	docker-compose -f $(FILE) down --rmi all --volumes --remove-orphans

fclean : clean
	docker system prune -af --volumes

tls-gen:
	@if [ ! -f nginx/certs/cert.pem ] || [ ! -f nginx/certs/key.pem ]; then \
		openssl req -x509 -nodes -out nginx/certs/cert.pem  -keyout \
		nginx/certs/key.pem -subj "/C=FR/ST=IDF/L=Paris/O=42/OU=42/CN=aaduan-b.42.fr/UID=aaduan-b"; \
	else \
		echo "TLS certificate and key already exist."; \
	fi


re : fclean build tls-gen
