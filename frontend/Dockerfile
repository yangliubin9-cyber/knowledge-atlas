# ---------- 构建阶段 ----------
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---------- 运行阶段 ----------
# 必须 nginx:alpine：healthcheck 依赖 busybox wget；
# 官方镜像 entrypoint 自动对 /etc/nginx/templates/*.template 做 envsubst → /etc/nginx/conf.d/
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template

# 后端上游地址（compose/Helm 注入覆盖；铁律七：参数化、有默认值）
ENV BACKEND_UPSTREAM=http://backend:8000

EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/healthz || exit 1
