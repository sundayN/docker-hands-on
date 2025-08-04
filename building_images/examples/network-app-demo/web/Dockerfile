FROM nginx:alpine

COPY index.html /usr/share/nginx/html/

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD wget -O- http://localhost:80 >/dev/null || exit 1
