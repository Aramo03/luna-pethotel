FROM node:22-alpine AS build
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine
COPY deploy/nginx/http.conf /etc/nginx/luna-http.conf
COPY deploy/nginx/https.conf /etc/nginx/luna-https.conf
COPY deploy/web-entrypoint.sh /web-entrypoint.sh
COPY --from=build /src/dist /usr/share/nginx/html
RUN chmod +x /web-entrypoint.sh
EXPOSE 80 443
ENTRYPOINT ["/web-entrypoint.sh"]
