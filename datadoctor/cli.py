"""Command-line interface for DataDoctor.AI"""
import click
import os
from pathlib import Path


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """DataDoctor.AI - AI-powered CRM data cleaning and deduplication."""
    pass


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.argument("output_file", type=click.Path())
@click.option("--threshold", "-t", default=85, type=int, help="Similarity threshold (0-100)")
@click.option("--method", "-m", default="blocking",
              type=click.Choice(["pairwise", "blocking", "embedding"]),
              help="Deduplication method")
@click.option("--api-key", envvar="DATADOCTOR_API_KEY", help="API key for remote server")
@click.option("--api-url", envvar="DATADOCTOR_API_URL", default="http://localhost:8000",
              help="API server URL")
@click.option("--local", is_flag=True, help="Run locally without API server")
def clean(input_file, output_file, threshold, method, api_key, api_url, local):
    """Clean and deduplicate a CSV file.

    Examples:
        # Local processing
        datadoctor clean messy.csv cleaned.csv --local

        # Remote processing (requires API server)
        datadoctor clean messy.csv cleaned.csv --api-key dd_your_key
    """
    if local:
        # Use local processing
        from datadoctor.core.cleaner import CRMCleaner

        click.echo(f"Processing {input_file} locally...")
        cleaner = CRMCleaner()

        result = cleaner.pipeline(
            input_csv=input_file,
            output_csv=output_file,
            dedupe_threshold=threshold,
            dedupe_method=method
        )

        click.echo(f"✓ Input rows: {result['input_rows']}")
        click.echo(f"✓ Duplicates found: {result['duplicates_found']}")
        click.echo(f"✓ Output rows: {result['output_rows']}")
        click.echo(f"✓ Saved to: {result['output_path']}")
    else:
        # Use API server
        if not api_key:
            click.echo("Error: API key required. Set DATADOCTOR_API_KEY or use --api-key")
            click.echo("Or use --local to process locally without API server")
            return

        from datadoctor import DataDoctorClient

        click.echo(f"Processing {input_file} via API at {api_url}...")
        client = DataDoctorClient(api_key=api_key, base_url=api_url)

        try:
            result = client.clean_file(
                input_path=input_file,
                output_path=output_file,
                dedupe_method=method,
                threshold=threshold,
                show_progress=True
            )
            click.echo("✓ Done!")
        except Exception as e:
            click.echo(f"✗ Error: {e}", err=True)


@cli.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--api-key", envvar="DATADOCTOR_API_KEY", required=True)
@click.option("--api-url", envvar="DATADOCTOR_API_URL", default="http://localhost:8000")
def analyze(file, api_key, api_url):
    """Analyze data quality of a CSV file."""
    from datadoctor import DataDoctorClient

    client = DataDoctorClient(api_key=api_key, base_url=api_url)

    click.echo(f"Analyzing {file}...")

    try:
        file_id = client.upload_file(file)
        quality = client.analyze_data_quality(file_id)

        click.echo("\nData Quality Report:")
        click.echo(f"  Total records: {quality['total_records']}")
        click.echo(f"  Average score: {quality['data_quality_summary']['average_score']:.1f}/100")
        click.echo(f"  Clean: {quality['data_quality_summary']['clean']}")
        click.echo(f"  Needs fix: {quality['data_quality_summary']['needs_fix']}")
        click.echo(f"  Poor: {quality['data_quality_summary']['poor']}")
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8000, type=int, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload (development)")
def serve(host, port, reload):
    """Start the DataDoctor.AI API server."""
    import uvicorn

    click.echo(f"Starting DataDoctor.AI API server on {host}:{port}")
    click.echo(f"API docs will be available at http://{host}:{port}/docs")

    uvicorn.run(
        "datadoctor.api.server:app",
        host=host,
        port=port,
        reload=reload
    )


@cli.command()
@click.option("--api-url", envvar="DATADOCTOR_API_URL", default="http://localhost:8000")
def health(api_url):
    """Check API server health."""
    import requests

    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            click.echo(f"✓ Server is healthy")
            click.echo(f"  Status: {data['status']}")
            click.echo(f"  Version: {data.get('version', 'unknown')}")
        else:
            click.echo(f"✗ Server returned status {response.status_code}")
    except Exception as e:
        click.echo(f"✗ Cannot connect to server: {e}")


@cli.command()
@click.option("--api-key", envvar="DATADOCTOR_API_KEY", required=True)
@click.option("--api-url", envvar="DATADOCTOR_API_URL", default="http://localhost:8000")
def limits(api_key, api_url):
    """Check your rate limit status."""
    from datadoctor import DataDoctorClient

    client = DataDoctorClient(api_key=api_key, base_url=api_url)

    try:
        status = client.get_rate_limit_status()
        click.echo("Rate Limit Status:")
        click.echo(f"  This minute: {status['requests_this_minute']}/{status['limit_per_minute']}")
        click.echo(f"  This hour: {status['requests_this_hour']}/{status['limit_per_hour']}")
        click.echo(f"  Remaining (minute): {status['minute_remaining']}")
        click.echo(f"  Remaining (hour): {status['hour_remaining']}")
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
