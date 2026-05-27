"""
cli.py
------
CLI entry point for the Binance Futures Testnet Trading Bot.
Parses command-line arguments using argparse, runs validations,
executes the order request, and displays the formatted outcomes.
"""

import sys
import argparse
from typing import List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.logging_config import setup_logging, get_logger
from bot.orders import process_and_place_order, OrderExecutionResult

# Initialize the rich console for beautiful, colored terminal outputs
console = Console()
logger = get_logger("cli")


def build_parser() -> argparse.ArgumentParser:
    """
    Build and configure the command-line argument parser.

    Returns:
        An argparse.ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        description="Binance USDT-M Futures Testnet Trading Bot CLI. Place MARKET and LIMIT orders safely.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET BUY order:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a LIMIT SELL order:
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000
        """
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="The trading pair symbol (e.g. BTCUSDT, ETHUSDT)."
    )
    
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        help="Order side: BUY or SELL."
    )
    
    parser.add_argument(
        "--type",
        type=str,
        required=True,
        help="Order type: MARKET or LIMIT."
    )
    
    parser.add_argument(
        "--quantity",
        type=str,
        required=True,
        help="The quantity to trade (e.g. 0.001)."
    )
    
    parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="The order price (required only for LIMIT orders)."
    )
    
    return parser


def display_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None
) -> None:
    """Prints a beautiful summary of the outgoing order request."""
    divider = "=" * 50
    console.print(f"[yellow]{divider}[/yellow]")
    console.print("[bold yellow]ORDER REQUEST[/bold yellow]")
    console.print(f"[yellow]{divider}[/yellow]")
    
    console.print(f"Symbol      : [cyan]{symbol.upper().strip()}[/cyan]")
    console.print(f"Side        : [cyan]{side.upper().strip()}[/cyan]")
    console.print(f"Type        : [cyan]{order_type.upper().strip()}[/cyan]")
    console.print(f"Quantity    : [cyan]{quantity.strip()}[/cyan]")
    if order_type.upper().strip() == "LIMIT" and price:
        console.print(f"Price       : [cyan]{price.strip()}[/cyan]")
    console.print()


def display_response_details(result: OrderExecutionResult) -> None:
    """Prints a styled representation of the successful order placement response."""
    divider = "=" * 50
    console.print(f"[green]{divider}[/green]")
    console.print("[bold green]ORDER RESPONSE[/bold green]")
    console.print(f"[green]{divider}[/green]")
    
    console.print(f"Order ID    : [bold white]{result.order_id}[/bold white]")
    console.print(f"Status      : [bold white]{result.status}[/bold white]")
    
    if result.order_type == "MARKET":
        # Format executed quantity and average price cleanly
        executed_qty_str = f"{result.executed_qty:.4f}".rstrip("0").rstrip(".") if result.executed_qty else "0"
        console.print(f"ExecutedQty : [bold white]{executed_qty_str}[/bold white]")
        
        if result.avg_price:
            avg_price_str = f"{result.avg_price:.2f}"
            console.print(f"Avg Price   : [bold white]{avg_price_str}[/bold white]")
        else:
            console.print("Avg Price   : [bold white]N/A (Not Filled Yet)[/bold white]")
            
    else:  # LIMIT Order
        # LIMIT orders might not be immediately executed, so we print their limit price
        price_str = f"{result.price:.2f}" if result.price else "N/A"
        console.print(f"Price       : [bold white]{price_str}[/bold white]")
        
    console.print()
    
    # Success banner
    if result.order_type == "MARKET":
        console.print("[bold green]SUCCESS: Order placed successfully.[/bold green]\n")
    else:
        console.print("[bold green]SUCCESS: Limit order placed successfully.[/bold green]\n")


def display_error(error_message: str) -> None:
    """Displays an error message in an eye-catching, styled terminal block."""
    divider = "=" * 50
    console.print(f"[red]{divider}[/red]")
    console.print("[bold red]ORDER ERROR[/bold red]")
    console.print(f"[red]{divider}[/red]")
    console.print(f"[bold red]ERROR: {error_message}[/bold red]\n")


def display_bonus_summary_table(result: OrderExecutionResult) -> None:
    """Displays a supplementary Rich table summarizing the execution details."""
    table = Table(title="Order Execution Summary", show_header=True, header_style="bold magenta")
    table.add_column("Parameter", style="cyan", justify="left")
    table.add_column("Value", style="magenta", justify="left")
    
    table.add_row("Symbol", result.symbol)
    table.add_row("Side", result.side)
    table.add_row("Order Type", result.order_type)
    table.add_row("Requested Qty", str(result.quantity))
    
    if result.order_type == "LIMIT":
        table.add_row("Limit Price", f"${result.price:,.2f}" if result.price else "N/A")
        
    if result.success:
        table.add_row("Order ID", str(result.order_id))
        table.add_row("Execution Status", f"[bold green]{result.status}[/bold green]")
        if result.order_type == "MARKET":
            table.add_row("Executed Qty", str(result.executed_qty))
            table.add_row("Avg Fill Price", f"${result.avg_price:,.2f}" if result.avg_price else "N/A")
    else:
        table.add_row("Result", "[bold red]FAILED[/bold red]")
        table.add_row("Error Reason", f"[red]{result.error_message}[/red]")
        
    console.print(table)
    console.print()


def main(args_list: Optional[List[str]] = None) -> int:
    """
    Main function of the CLI bot.
    Initializes setup, parses arguments, runs core bot processes, and handles printing.
    """
    # 1. Initialize logging
    setup_logging()
    logger.info("Trading Bot CLI started.")
    
    # 2. Parse command line arguments
    parser = build_parser()
    args = parser.parse_args(args_list)
    
    # 3. Print the Order Request panel
    display_request_summary(
        symbol=args.symbol,
        side=args.side,
        order_type=args.type,
        quantity=args.quantity,
        price=args.price
    )
    
    # 4. Trigger order execution
    logger.info(
        "Initiating order processing: symbol=%s, side=%s, type=%s, qty=%s, price=%s",
        args.symbol, args.side, args.type, args.quantity, args.price
    )
    
    with console.status("[bold yellow]Connecting to Binance USDT-M Futures Testnet...[/bold yellow]") as status:
        result = process_and_place_order(
            symbol_raw=args.symbol,
            side_raw=args.side,
            type_raw=args.type,
            quantity_raw=args.quantity,
            price_raw=args.price
        )
        
    # 5. Handle output presentation
    if result.success:
        display_response_details(result)
        # Display our bonus Rich table
        display_bonus_summary_table(result)
        logger.info("Order execution succeeded. OrderId: %s", result.order_id)
        return 0
    else:
        # If it was a validation error or api error
        display_error(result.error_message or "Unknown execution error.")
        display_bonus_summary_table(result)
        logger.error("Order execution failed. Reason: %s", result.error_message)
        return 1


if __name__ == "__main__":
    sys.exit(main())
