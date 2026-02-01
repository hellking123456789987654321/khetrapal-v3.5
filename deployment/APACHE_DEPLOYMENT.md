# Apache Deployment Configuration for Super SOC Platform

## Prerequisites
1. Apache HTTP Server for Windows
2. mod_wsgi for Python
3. mod_proxy and mod_proxy_http modules enabled

## Installation Steps

### 1. Install Apache for Windows
Download from: https://www.apachelounge.com/download/
Extract to: C:\Apache24

### 2. Install mod_wsgi
```powershell
.\venv\Scripts\python.exe -m pip install mod_wsgi
.\venv\Scripts\mod_wsgi-express module-config
```

### 3. Copy mod_wsgi to Apache
The output from the previous command will show the LoadModule line.
Copy the .so file to C:\Apache24\modules\

### 4. Configure Apache

Copy the provided configuration files:
- httpd-vhosts.conf -> C:\Apache24\conf\extra\httpd-vhosts.conf
- .htaccess -> frontend\.htaccess

### 5. Enable Required Modules

Edit C:\Apache24\conf\httpd.conf and uncomment:
```
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
LoadModule rewrite_module modules/mod_rewrite.so
LoadModule headers_module modules/mod_headers.so
```

Add the mod_wsgi module line from step 2.

Also uncomment:
```
Include conf/extra/httpd-vhosts.conf
```

### 6. Start Apache
```powershell
C:\Apache24\bin\httpd.exe -k install
C:\Apache24\bin\httpd.exe -k start
```

## Access URLs

- Frontend: http://localhost:80
- Backend API: http://localhost:80/api/
- Swagger Docs: http://localhost:80/api/docs

## Troubleshooting

### Check Apache Error Log
```
C:\Apache24\logs\error.log
```

### Test Configuration
```powershell
C:\Apache24\bin\httpd.exe -t
```

### Restart Apache
```powershell
C:\Apache24\bin\httpd.exe -k restart
```

### Stop Apache
```powershell
C:\Apache24\bin\httpd.exe -k stop
```

## Production Notes

For production deployment:
1. Change ServerName to your domain
2. Enable SSL with mod_ssl
3. Set proper file permissions
4. Configure firewall rules
5. Use environment-specific .env files
6. Enable security headers
7. Configure log rotation
