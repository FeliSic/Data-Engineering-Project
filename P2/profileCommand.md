se forzó mediante este comando de PowerShell:

powershell

@'
pipeline_ecommerce:
target: dev
outputs:
dev:
type: postgres
host: ep-wandering-bonus-ad04be8x-pooler.c-2.us-east-1.aws.neon.tech
user: neondb_owner
password: npg_WRlT9acOMCq5
port: 5432
dbname: neondb
schema: analitica
threads: 1
'@ | Out-File -FilePath "$HOME\.dbt\profiles.yml" -Encoding utf8
