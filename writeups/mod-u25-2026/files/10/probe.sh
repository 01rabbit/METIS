#!/bin/sh
python3 -c "import numpy; print(\"numpy\", numpy.__version__)" 2>&1
python3 -c "import torch; print(\"torch\", torch.__version__)" 2>&1 | tail -1
python3 -c "import onnxruntime; print(\"ort\", onnxruntime.__version__)" 2>&1 | tail -1
python3 -c "import safetensors, PIL; print(\"st+PIL ok\")" 2>&1 | tail -1
echo done
