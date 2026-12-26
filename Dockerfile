# Browser demo: only hands out files; the Python runs in the visitor's browser.
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY demo/nginx.conf /etc/nginx/conf.d/default.conf
WORKDIR /usr/share/nginx/html
COPY demo/index.html demo/worker.js demo/config.js ./
COPY CLIMainInterface.py ./
COPY Question1 Question1
COPY Question2 Question2
COPY Question3 Question3
COPY Datasets/DatasetLoader.py Datasets/*1000.txt Datasets/*10000.txt Datasets/
EXPOSE 8080
