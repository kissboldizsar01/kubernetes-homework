#!/bin/bash
# nginx/nginx.conf és nginx/index.html -> k8s/nginx-configmap.yaml
{
  printf 'apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: nginx-config\n  namespace: cpawuc\ndata:\n'
  printf '  nginx.conf: |\n'
  sed -e 's/\r$//' -e 's/^/    /' -e '$a\' nginx/nginx.conf
  printf '  index.html: |\n'
  sed -e 's/\r$//' -e 's/^/    /' -e '$a\' nginx/index.html
} > k8s/nginx-configmap.yaml