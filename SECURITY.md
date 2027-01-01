# Security

## What youk is

youk (`next/hunt`) is a local developer tool. It copies code you point it at into a throwaway working directory, runs a coding agent over that copy, and keeps a fault only when a test fails twice. It writes under that working directory and makes calls to whatever model provider you configure. It has no network-facing surface of its own and does not phone home.

## Faults youk finds in other people's code

A hunt over third-party code can surface real, unfixed faults. Treat those as sensitive. Do not publish the place, the method, or a reproduction of a live fault in someone else's product without that project's agreement. This repository publishes counts and classes only.

## Reporting a vulnerability in youk itself

Open a private report through GitHub Security Advisories on this repository. Please do not file a public issue for a security problem.
