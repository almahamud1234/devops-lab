# Part 22: Observability (Monitoring, Metrics, Logs & Alerting)

## ১. কেন লাগে? (Why We Need It)
- **বাংলায়:** প্রোডাকশনে অ্যাপ ডিপ্লয় করার পর হঠাৎ সার্ভার ডাউন হলে, CPU/RAM ভরে গেলে বা রেসপন্স স্লো হলে Observability ছাড়া বোঝা যায় না ঠিক কোথায় সমস্যা হচ্ছে। ব্যবহারকারীরা অভিযোগ করার আগেই যেন ইঞ্জিনিয়াররা সতর্কবার্তা (Alert) পান এবং দ্রুত মূল কারণ (Root Cause) খুঁজে সমাধান করতে পারেন, সেজন্য Observability অপরিহার্য।
- **In English:** Without visibility into live systems, outages and slowdowns are discovered by users instead of engineers, increasing Mean Time to Detect (MTTD) and Mean Time to Resolve (MTTR). Observability gives actionable signals to catch anomalies early and diagnose root causes fast.

## ২. কীভাবে কাজ করে? (How It Works)
1. **Metrics ("কী ঘটছে" — সংখ্যাগত পরিমাপ):** সময়ের সাথে CPU, RAM, রিকোয়েস্ট সংখ্যা ও লেটেন্সি ট্র্যাক করে। **Prometheus** নির্দিষ্ট সময় পরপর (`scrape_interval: 15s`) টার্গেট সার্ভিসের `/metrics` এন্ডপয়েন্ট থেকে ডেটা সংগ্রহ (Pull/Scrape) করে এবং **Grafana** তা ড্যাশবোর্ডে দেখায়।
2. **Logs ("কেন ঘটছে" — ঘটনার বিবরণ):** অ্যাপ ও সার্ভারের প্রতিটি ইভেন্ট রেকর্ড করে। **JSON Structured Logs** ব্যবহার করলে `ERROR` বা নির্দিষ্ট স্ট্যাটাস কোড দ্রুত ফিল্টার করা যায়।
3. **Traces ("কোথায় আটকাচ্ছে" — রিকোয়েস্টের যাত্রাপথ):** মাইক্রোসার্ভিসে একটি রিকোয়েস্ট কোন সার্ভিসে কত সময় নিল তা শুরু থেকে শেষ পর্যন্ত ট্র্যাক করে।
4. **Alerting:** PromQL শর্ত (যেমন `up == 0`) নির্দিষ্ট সময় (`for: 1m`) ধরে সত্য থাকলে অ্যালার্ট ট্রিগার হয়ে অন-কল টিমকে জানায়।

## Common Interview Questions
1. **What are the three pillars of observability?** Metrics, Logs, and Traces.
2. **How does Prometheus collect metrics?** Primarily via a pull model—scraping HTTP `/metrics` endpoints exposed by targets or exporters on a configured interval.
3. **Why include a `for` duration in alert rules?** To prevent alert fatigue from brief, self-recovering spikes and ensure an issue persists before notifying engineers.
