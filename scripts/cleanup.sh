#!/bin/bash

# Clean up development files and prepare for production

echo "🧹 Cleaning up for production..."

# Remove development files
rm -rf __pycache__
rm -rf **/__pycache__
rm -rf .pytest_cache
rm -rf **/.pytest_cache
rm -rf .cache

# Remove Next.js build cache
rm -rf web/.next
rm -rf web/out

# Remove logs
rm -rf logs/*.log

# Remove temporary files
find . -name "*.pyc" -delete
find . -name ".DS_Store" -delete
find . -name "*.backup" -delete

echo "✅ Cleanup complete!"
echo ""
echo "📦 Ready for production build"
