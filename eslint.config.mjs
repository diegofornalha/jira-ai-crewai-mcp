import js from '@eslint/js';
import typescript from '@typescript-eslint/eslint-plugin';
import typescriptParser from '@typescript-eslint/parser';
import prettier from 'eslint-config-prettier';
import globals from 'globals';

export default [
  // Base configuration
  js.configs.recommended,
  prettier,
  
  // Global ignores
  {
    ignores: [
      'dist/**',
      'node_modules/**',
      'coverage/**',
      '*.js',
      'src/mastra/**/*',
      'archive/**/*',
      'docs/**/*',
      '**/*.config.js',
      '**/*.config.mjs',
      '**/*.config.cjs',
      // Ignore files causing TypeScript parser errors
      'src/advanced-graphrag-cli.ts',
      'src/agents/**/*',
      'src/chatbot-server.ts',
      'src/data-quality-cli.ts',
      'src/delivery-dashboard-api.ts',
      'src/graphrag-cli.ts',
      'src/initialize-knowledge-graph.ts',
      'src/jira-sync.ts',
      'src/mint-ingestion-cli.ts',
      'src/neo4j-cli.ts',
      'src/neo4j-query-cli.ts',
      'src/phase1-implementation-cli.ts',
      'src/services/clockwork-pro-service.ts',
      'src/services/data-quality-assessment-service.ts',
      'src/services/delivery-analytics-service.ts',
      'src/services/graphrag/**/*',
      'src/services/mint-knowledge-ingestion.ts',
      'src/services/monitoring-service.ts',
      'src/services/neo4j-graphrag-service.ts',
      'src/services/neo4j-query-service.ts',
      'src/services/neo4j-service.ts',
      'src/services/time-tracking-service.ts',
      'src/time-tracking-cli.ts',
      'src/utils/**/*',
      'src/webhook-server.ts'
    ]
  },
  
  // TypeScript files configuration
  {
    files: ['**/*.ts', '**/*.tsx'],
    languageOptions: {
      parser: typescriptParser,
      parserOptions: {
        ecmaVersion: 2020,
        sourceType: 'module',
        project: './tsconfig.json',
        tsconfigRootDir: process.cwd()
      },
      globals: {
        ...globals.node,
        ...globals.es2020
      }
    },
    plugins: {
      '@typescript-eslint': typescript
    },
    rules: {
      // TypeScript specific rules - relaxed for now
      '@typescript-eslint/no-unused-vars': ['warn', { argsIgnorePattern: '^_' }],
      '@typescript-eslint/explicit-function-return-type': 'off',
      '@typescript-eslint/no-explicit-any': 'warn',
      '@typescript-eslint/no-non-null-assertion': 'warn',
      
      // General rules - relaxed for deployment
      'no-console': 'warn',
      'prefer-const': 'warn',
      'no-var': 'warn',
      'no-unreachable': 'warn',
      'no-unused-expressions': 'warn',
      'require-await': 'warn',
      'no-case-declarations': 'warn',
      
      // Disable base rules that conflict with TypeScript
      'no-unused-vars': 'off',
      'no-undef': 'off'
    }
  },
  
  // Test files - relaxed rules
  {
    files: ['**/*.test.ts', '**/*.spec.ts', '**/*-test.ts', 'tests/**/*.ts'],
    rules: {
      '@typescript-eslint/no-explicit-any': 'off',
      'no-console': 'off'
    }
  },
  
  // CLI tools and scripts - allow console
  {
    files: ['src/*-cli.ts', 'src/test-*.ts'],
    rules: {
      'no-console': 'off'
    }
  },
  
  // API endpoints - stricter rules
  {
    files: ['api/**/*.ts', 'src/chatbot-server.ts'],
    rules: {
      '@typescript-eslint/no-explicit-any': 'error',
      'no-console': 'error'
    }
  }
];