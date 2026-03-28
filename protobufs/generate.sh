#!/bin/bash
set -e
echo "Installing grpcio-tools to common_models..."
cd /Users/mac/Developer/K8s-Project/AlphaStream/libs/common_models
uv add grpcio-tools protobuf

echo "Compiling models.proto..."
cd /Users/mac/Developer/K8s-Project/AlphaStream
python -m grpc_tools.protoc -I protobufs --python_out=libs/common_models/src/common_models protobufs/models.proto

echo "Adding empty init files to ensure proper imports if needed..."
touch libs/common_models/src/common_models/__init__.py
echo "Protobuf models compiled successfully."
