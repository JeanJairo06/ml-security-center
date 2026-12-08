"""Entrada definitiva: cliente acreditado con interrupción al primer fallo."""

from proxy_cost_client import main


if __name__ == "__main__":
    main(fail_fast=True)
