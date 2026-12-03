# =========================================================
# DEVELOPMENT
# =========================================================

FROM node:16 AS development

# NEW: Shows during docker build
RUN echo "========================================"
RUN echo ">>> BUILDING DEVELOPMENT STAGE <<<"
RUN echo "========================================"

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

ARG REACT_APP_API_HOST
ARG REACT_APP_ENV

ENV REACT_APP_API_HOST=$REACT_APP_API_HOST
ENV REACT_APP_ENV=$REACT_APP_ENV

EXPOSE 3000

# NEW: Shows when container starts
CMD ["sh", "-c", "echo '>>> RUNNING DEVELOPMENT STAGE - React npm start - PORT 3000 <<<'; npm start"]


# =========================================================
# PRODUCTION BUILD
# =========================================================

FROM node:16 AS builder

# NEW: Shows during production build
RUN echo "========================================"
RUN echo ">>> BUILDING PRODUCTION BUILDER STAGE <<<"
RUN echo "========================================"

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

ARG REACT_APP_API_HOST
ARG REACT_APP_ENV

ENV REACT_APP_API_HOST=$REACT_APP_API_HOST
ENV REACT_APP_ENV=$REACT_APP_ENV

RUN npm run build


# =========================================================
# PRODUCTION
# =========================================================

FROM nginx:alpine AS production

# NEW: Shows during production image build
RUN echo "========================================"
RUN echo ">>> BUILDING PRODUCTION NGINX STAGE <<<"
RUN echo "========================================"

COPY --from=builder /app/build /usr/share/nginx/html

COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

# NEW: Shows when production container starts
CMD ["sh", "-c", "echo '>>> RUNNING PRODUCTION STAGE - NGINX - PORT 80 <<<'; nginx -g 'daemon off;'"]