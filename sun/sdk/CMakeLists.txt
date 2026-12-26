cmake_minimum_required(VERSION 3.26)
project(check LANGUAGES C CXX)
find_package(Python REQUIRED COMPONENTS Interpreter Development.Module)
execute_process(COMMAND "${Python_EXECUTABLE}" -c "import bsk_sdk; print(bsk_sdk.cmake_config_dir(),end='')" OUTPUT_VARIABLE bsk-sdk_DIR)
find_package(bsk-sdk CONFIG REQUIRED)
set(root "${CMAKE_CURRENT_SOURCE_DIR}/../../b/src")
set(dir "${root}/fswAlgorithms/attGuidance/sunSafePoint")
bsk_add_swig_module(TARGET sunSafePoint INTERFACE "${dir}/sunSafePoint.i"
  SOURCES "${dir}/sunSafePoint.c" INCLUDE_DIRS "${dir}" "${root}" OUTPUT_DIR "${CMAKE_BINARY_DIR}/pkg")
