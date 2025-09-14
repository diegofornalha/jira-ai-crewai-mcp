#!/bin/bash

# ⚠️  SECURITY WARNING: DO NOT COMMIT REAL CREDENTIALS TO VERSION CONTROL
# This script template shows how to set up Vercel environment variables
# Replace all placeholder values with your actual credentials before use

# Vercel Environment Variables Setup Script
TOKEN="your-vercel-token-here"

echo "Setting up environment variables for Vercel deployment..."
echo "⚠️  WARNING: Ensure you have replaced all placeholder values with real credentials!"
echo "⚠️  NEVER commit real credentials to version control!"
echo ""

# Neo4j Configuration
echo "Adding Neo4j environment variables..."
echo "neo4j+s://your-instance.databases.neo4j.io" | vercel env add NEO4J_URI production --token $TOKEN --yes
echo "neo4j" | vercel env add NEO4J_USER production --token $TOKEN --yes  
echo "your-neo4j-password-here" | vercel env add NEO4J_PASSWORD production --token $TOKEN --yes

# Jira Configuration
echo "Adding Jira environment variables..."
echo "your-domain.atlassian.net" | vercel env add JIRA_DOMAIN production --token $TOKEN --yes
echo "your-email@example.com" | vercel env add JIRA_EMAIL production --token $TOKEN --yes
echo "your-jira-api-token-here" | vercel env add JIRA_API_TOKEN production --token $TOKEN --yes

# Node Environment
echo "Adding Node environment variables..."
echo "production" | vercel env add NODE_ENV production --token $TOKEN --yes

echo "Environment variables setup complete!"
echo "Please verify in Vercel dashboard: https://vercel.com/your-username/your-project/settings/environment-variables"