PARAMS_ONELINE='{"platforms":["iOS","Android"],"config":{"build_type":"release","enable_tests":true,"version":"1.0.0"},"targets":[{"name":"iPhone","arch":"arm64"},{"name":"Simulator","arch":"x86_64"}]}'
curl -X POST -u user:api-token \
#   -H "Jenkins-Crumb:$CRUMB" \
  --data-urlencode "pipelineParams=$PARAMS_ONELINE" \
  'http://106.54.239.20:8080/jenkins/job/build_app/buildWithParameters?token=Naive'