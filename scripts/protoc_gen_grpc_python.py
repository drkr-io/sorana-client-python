"""protoc plugin that runs grpcio-tools' built-in grpc_python generator.

grpcio-tools ships the generator inside its protoc, not as a plugin
executable, so buf cannot call it directly. This plugin takes buf's
CodeGeneratorRequest, hands its files to grpc_tools.protoc as a descriptor
set and returns the generated files. Run it under the pinned grpcio-tools
(see buf.gen.yaml).
"""

import pathlib
import sys
import tempfile

from google.protobuf import descriptor_pb2
from google.protobuf.compiler import plugin_pb2
from grpc_tools import protoc


def main() -> int:
    req = plugin_pb2.CodeGeneratorRequest.FromString(sys.stdin.buffer.read())
    # grpc_tools.protoc itself handles proto3 optional fields.
    resp = plugin_pb2.CodeGeneratorResponse(supported_features=plugin_pb2.CodeGeneratorResponse.FEATURE_PROTO3_OPTIONAL)
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        fds = descriptor_pb2.FileDescriptorSet(file=req.proto_file)
        (root / "in.pb").write_bytes(fds.SerializeToString())
        out = root / "out"
        out.mkdir()
        args = ["protoc", f"--descriptor_set_in={root / 'in.pb'}", f"--grpc_python_out={out}"]
        if req.parameter:
            args[-1] = f"--grpc_python_out={req.parameter}:{out}"
        if protoc.main([*args, *req.file_to_generate]) != 0:
            resp.error = "grpc_tools.protoc failed"
        else:
            for path in sorted(out.rglob("*.py")):
                resp.file.add(name=path.relative_to(out).as_posix(), content=path.read_text())
    sys.stdout.buffer.write(resp.SerializeToString())
    return 0


if __name__ == "__main__":
    sys.exit(main())
