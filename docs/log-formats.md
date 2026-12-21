# Supported log formats

loganalyzer reads the two classic web server formats used by Apache and Nginx by default.

## Common Log Format

~~~
203.0.113.5 - - [10/Oct/2026:13:55:36 +0600] "GET /index.html HTTP/1.1" 200 2326
~~~

## Combined Log Format

The same line followed by the referrer and the user agent:

~~~
203.0.113.5 - - [10/Oct/2026:13:55:36 +0600] "GET /index.html HTTP/1.1" 200 2326 "-" "Mozilla/5.0"
~~~

## How lines are handled

| Situation | Behaviour |
|---|---|
| Size is <code>-</code> | Counted as 0 bytes |
| Query string in the path (<code>/search?q=a</code>) | Removed, so all searches count as <code>/search</code> |
| Line does not match the format | Skipped and counted; the report shows how many were skipped |
| Blank line | Ignored silently |
| Time zone offset | Kept; the hour-of-day chart uses the hour written in the log |

## Not supported (yet)

- Custom Nginx or Apache log formats (for example JSON logs)
- Compressed files such as <code>access.log.gz</code>; decompress first, or pipe them in with <code>zcat access.log.gz | loganalyzer -</code>
- IPv6 addresses are parsed, but no geolocation or reverse DNS is done
