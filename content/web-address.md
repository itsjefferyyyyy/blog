---
title: What happens when you type a web address
summary: Between pressing Enter and seeing the page, your computer asks for directions, agrees on a secret and orders a lot of files.
topic: it
cover_image: /covers/servers.jpg
cover_alt: Rows of blocks of different heights, a few of them lit up
---
## Asking for directions

You type `example.com` and press Enter. Computers find each other by number, not by name, so your browser first needs the number behind that name. It asks a service called **DNS**, which works like a phone book for the internet.

You can ask it yourself in a terminal:

```bash
nslookup example.com
```

The answer is an IP address. Your computer remembers it for a while, so the next visit is faster.

## Agreeing on a secret

Now your browser contacts the server at that address. Before anything private is sent, two things happen.

1. The server shows a certificate, which proves that it really speaks for `example.com`.
2. Both sides agree on a secret key that nobody listening in can work out.

From then on everything is encrypted. That is the "s" in `https`.

It does not mean that the website is honest. It only means that nobody in between can read or change what you exchange with it.

## Ordering the page

The browser sends a short request. In its simplest form it looks like this:

```http
GET / HTTP/1.1
Host: example.com
```

The server replies with HTML, a text file that describes the page. It usually mentions more files, such as images, fonts and scripts, and the browser requests those as well.

## Drawing it

While files are still arriving, the browser works out where everything goes and paints it on the screen. That is why some pages appear bit by bit.

On a fast connection, all of this can take less than a second.
