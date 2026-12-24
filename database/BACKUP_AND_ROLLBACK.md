# Database Backup, Migration & Rollback Guide

## 1. Mandatory Pre-Migration Backup

### MySQL 8.0 Production Backup
Always take a consistent snapshot before running `001_razorpay_integration.sql`:

```bash
mysqldump --single-transaction --routines --triggers -u <db_user> -p nexacart_ecommerce > backup_pre_razorpay_$(date +%Y%m%d_%H%M%S).sql
```

### Local SQLite Preview Backup (if using `USE_SQLITE_FALLBACK=1`)
```powershell
Copy-Item instance\nexacart_dev.db instance\nexacart_dev.db.bak
```

## 2. Apply Razorpay Schema Migration

### MySQL 8.0
```bash
mysql -u <db_user> -p nexacart_ecommerce < database/migrations/001_razorpay_integration.sql
```

## 3. Rollback Procedure

### Option A: Schema Rollback (Preserves Existing Orders/Users)
```bash
mysql -u <db_user> -p nexacart_ecommerce < database/migrations/rollback_001_razorpay.sql
```

### Option B: Full Point-in-Time Restore from Backup
```bash
mysql -u <db_user> -p nexacart_ecommerce < backup_pre_razorpay_<timestamp>.sql
```
