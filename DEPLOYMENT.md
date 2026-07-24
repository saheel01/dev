# Flask App — Manual Deployment Guide (Ubuntu 26.04)

Deploys `flask-app` using **Gunicorn** (WSGI server) + **systemd** (process manager) + **Nginx** (reverse proxy).

Assumed layout:

```
~/flask-app/
├── app/               # Flask application package
├── db/
├── nginx/             # your nginx config lives here
├── requirements.txt
├── tests/
├── venv/              # virtualenv
└── wsgi.py            # WSGI entry point, exposes the Flask app object
```

> **Before you start — confirm two things:**
> 1. Open `wsgi.py` and note the name of the Flask object it exposes. The convention is a variable called `app`, so Gunicorn is told to load `wsgi:app`. If yours is named differently (e.g. `application`), adjust accordingly.
> 2. Look inside `nginx/` — you may already have a server block you can reuse instead of writing one from scratch (Step 5).

---

## 1. System packages

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip nginx
```

Nginx starts automatically after install. Confirm:

```bash
systemctl status nginx --no-pager
```

---

## 2. Python dependencies + Gunicorn

From the project root with the venv active:

```bash
cd ~/flask-app
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn        # add it to requirements.txt too if not already there
```

---

## 3. Smoke-test Gunicorn manually

Before wiring up systemd, make sure Gunicorn can actually serve the app:

```bash
gunicorn --workers 3 --bind 0.0.0.0:8000 wsgi:app
```

In another terminal (or a browser at `http://<server-ip>:8000`):

```bash
curl http://127.0.0.1:8000
```

If you get your app's response, it works. Press `Ctrl+C` to stop, then deactivate:

```bash
deactivate
```

> If you get `Failed to find application object 'app' in 'wsgi'`, the object in `wsgi.py` has a different name — use `wsgi:<name>`.

---

## 4. systemd service (keeps Gunicorn running)

We'll bind Gunicorn to a **Unix socket** rather than a TCP port — it's the standard, slightly faster local pattern and keeps Gunicorn off the public network. Nginx talks to the socket.

Create the service file:

```bash
sudo nano /etc/systemd/system/flask-app.service
```

Paste (adjust `User`, paths, and `wsgi:app` if needed):

```ini
[Unit]
Description=Gunicorn instance for flask-app
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/flask-app
Environment="PATH=/home/ubuntu/flask-app/venv/bin"
ExecStart=/home/ubuntu/flask-app/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/home/ubuntu/flask-app/flask-app.sock \
          -m 007 \
          wsgi:app

[Install]
WantedBy=multi-user.target
```

Notes:
- `Group=www-data` + `-m 007` let Nginx (which runs as `www-data`) read the socket.
- If your app needs environment variables (secret keys, DB URLs), add more `Environment=` lines, or use `EnvironmentFile=/home/ubuntu/flask-app/.env`.

Enable and start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now flask-app
sudo systemctl status flask-app --no-pager
```

You should see `active (running)` and a `flask-app.sock` file appear in `~/flask-app/`.

---

## 5. Nginx reverse proxy

If your `nginx/` folder already has a server block, adapt it. Otherwise create one:

```bash
sudo nano /etc/nginx/sites-available/flask-app
```

```nginx
server {
    listen 80;
    server_name your_domain_or_ip;   # e.g. example.com  or  203.0.113.10

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/ubuntu/flask-app/flask-app.sock;
    }

    # Optional: serve static files directly (faster than through Flask)
    # location /static/ {
    #     alias /home/ubuntu/flask-app/app/static/;
    # }
}
```

Enable the site and remove the default:

```bash
sudo ln -s /etc/nginx/sites-available/flask-app /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t          # test config syntax
sudo systemctl reload nginx
```

> **Permissions gotcha:** Nginx must be able to traverse into your home dir to reach the socket. If you get `502 Bad Gateway`, run:
> ```bash
> sudo chmod 755 /home/ubuntu
> ```

---

## 6. Firewall

If UFW is active:

```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH        # don't lock yourself out
sudo ufw status
```

Also make sure your cloud provider's security group / firewall allows ports 80 and 443.

---

## 7. Verify

```bash
curl http://your_domain_or_ip
```

Or hit it in a browser. You should see your app served through Nginx on port 80.

---

## 8. (Optional but recommended) HTTPS

If you pointed a real domain at the server:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your_domain -d www.your_domain
```

Certbot edits your Nginx config for TLS and sets up auto-renewal.

---

## Day-to-day operations

Deploy new code:

```bash
cd ~/flask-app
git pull                      # or however you push code
source venv/bin/activate
pip install -r requirements.txt
deactivate
sudo systemctl restart flask-app
```

Useful commands:

```bash
sudo systemctl restart flask-app     # restart app
sudo systemctl reload nginx          # reload nginx config
journalctl -u flask-app -f           # tail app logs (Gunicorn output)
sudo tail -f /var/log/nginx/error.log
```

---

## Troubleshooting quick reference

| Symptom | Likely cause | Fix |
|---|---|---|
| `502 Bad Gateway` | Nginx can't reach the socket | Check `systemctl status flask-app`; run `sudo chmod 755 /home/ubuntu`; confirm socket path matches in both files |
| `Failed to find application object` | Wrong object name in `ExecStart` | Match `wsgi:<name>` to the object in `wsgi.py` |
| Service won't start | Bad path / missing dep | `journalctl -u flask-app -n 50` to read the traceback |
| Static files 404 | Not served / wrong alias | Uncomment and fix the `/static/` block in Nginx |
| Changes don't show | Forgot to restart | `sudo systemctl restart flask-app` |
