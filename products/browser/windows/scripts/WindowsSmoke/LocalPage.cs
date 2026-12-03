using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;

namespace Optimus.Windows.Smoke;

internal sealed class LocalPage : IDisposable
{
    private readonly TcpListener listener = new(IPAddress.Loopback, 0);
    private readonly CancellationTokenSource stop = new();
    private readonly Task serving;
    private readonly Func<TcpClient, Stream> openStream;
    private int received;
    public bool Received => Requests > 0;
    public int Requests => Volatile.Read(ref received);
    public string Address { get; }
    internal LocalPage(Func<TcpClient, Stream>? openStream = null)
    {
        this.openStream = openStream ?? (client => client.GetStream());
        listener.Start(); Address = $"http://127.0.0.1:{((IPEndPoint)listener.LocalEndpoint).Port}/";
        serving = ServeAsync();
    }
    private async Task ServeAsync()
    {
        try
        {
            while (!stop.IsCancellationRequested)
            {
                using var client = await listener.AcceptTcpClientAsync(stop.Token);
                await ServeClientAsync(client);
            }
        }
        catch (Exception ex) when (stop.IsCancellationRequested &&
            ex is OperationCanceledException or SocketException or ObjectDisposedException) { }
    }

    private async Task ServeClientAsync(TcpClient client)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(stop.Token);
        deadline.CancelAfter(2000);
        try
        {
            using var stream = openStream(client);
            var input = new byte[4096];
            if (await stream.ReadAsync(input, deadline.Token) == 0) return;
            Interlocked.Increment(ref received);
            var body = Encoding.UTF8.GetBytes("<!doctype html><html><title>Optimus smoke</title><h1>Optimus isolated smoke page</h1><p>Loopback only.</p></html>");
            var header = Encoding.ASCII.GetBytes($"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nContent-Length: {body.Length}\r\nConnection: close\r\n\r\n");
            await stream.WriteAsync(header, deadline.Token); await stream.WriteAsync(body, deadline.Token);
        }
        catch (OperationCanceledException) when (deadline.IsCancellationRequested && !stop.IsCancellationRequested) { }
        catch (Exception ex) when (ex is IOException or SocketException) { }
    }

    public void Dispose() { stop.Cancel(); listener.Stop(); serving.GetAwaiter().GetResult(); stop.Dispose(); }
}
