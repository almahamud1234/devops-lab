# Part 23: DevSecOps & Container Security

## ১. কেন লাগে? (Why We Need It)
- **বাংলায়:** কোড দ্রুত ডিপ্লয় করতে গিয়ে যদি কনটেইনার `root` ইউজারে চলে, সিক্রেট কী কোড বা Git-এ থেকে যায়, অথবা ইমেজে পুরনো দুর্বলতা (CVE) থাকে, তাহলে সিস্টেমে বড় ধরনের আক্রমণ হতে পারে। DevSecOps শুরু থেকেই (Shift-Left) সিকিউরিটি যাচাই করে প্রোডাকশনকে নিরাপদ রাখে।
- **In English:** Moving fast without security guardrails leaves containers running as `root`, secrets exposed in code or history, and known vulnerabilities unpatched. DevSecOps shifts security checks left into development and CI/CD to catch risks early.

## ২. কীভাবে কাজ করে? (How It Works)
1. **Least Privilege & Non-Root Containers:** কনটেইনারের ভেতরে `root` ব্যবহার এড়িয়ে সীমিত অধিকারের ইউজার দিয়ে অ্যাপ চালানো হয়।
2. **Secret Hygiene:** সংবেদনশীল কী/পাসওয়ার্ড কোডে না রেখে সিক্রেট স্টোর বা এনভায়রনমেন্ট ভেরিয়েবলে রাখা হয় এবং `.gitignore` দিয়ে লোকাল সিক্রেট ফাইল বাদ রাখা হয়।
3. **Vulnerability & Configuration Scanning:** বিল্ট ইমেজ বা কনফিগারেশন ফাইল স্ক্যান করে দুর্বল প্যাকেজ বা ভুল কনফিগারেশন শনাক্ত করা হয়।
4. **Pipeline Guardrails:** CI/CD ওয়ার্কফ্লোতে অটোমেটেড চেক যুক্ত করে অনিরাপদ পরিবর্তন মূল ব্রাঞ্চে যাওয়ার আগেই আটকে দেওয়া হয়।

## Common Interview Questions
1. **What does "Shift Left" mean in DevSecOps?** Integrating security checks, secret scanning, and vulnerability tests early in the development and CI/CD lifecycle rather than waiting until after deployment.
2. **Why avoid running containers as `root`?** If an attacker escapes the container process, running as `root` increases the risk of privilege escalation on the host.
3. **Why keep secrets out of Git repositories?** Committed secrets can remain in Git history even after deletion and become exposed if repository access changes.
