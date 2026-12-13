#!/bin/bash

set -e

echo "Stopping existing application"

systemctl stop deployshield || true