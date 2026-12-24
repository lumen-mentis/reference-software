# Static SPA + NGINX same-origin reverse proxy. Build context: repository root.
FROM node:22-slim AS build
WORKDIR /src
COPY package.json package-lock.json ./
COPY ui/ ui/
COPY frontend/ frontend/
RUN npm ci && npm run build

FROM nginx:1.27-alpine
COPY docker/nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/frontend/dist/ /usr/share/nginx/html/
EXPOSE 80
