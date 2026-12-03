using System.Net;
using System.Net.Sockets;
using Optimus.Windows.Smoke;

internal static class LocalPageChecks
{
    // A controlled stream exercises the actual per-client deadline without relying on socket timing.
    private sealed class IdleStream : MemoryStream
    {
        public override async ValueTask<int> ReadAsync(Memory<byte> buffer, CancellationToken token = default)
        {
            await Task.Delay(Timeout.InfiniteTimeSpan, token);
            return 0;
        }
    }

    internal static async Task ClientRecoveryAsync()
    {
        var disconnected = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var accepted = 0;
        using var page = new LocalPage(client =>
        {
            switch (++accepted)
            {
                case 1: return new IdleStream();
                case 2:
                    disconnected.SetResult();
                    throw new IOException("Fixture peer disconnected.");
                default: return client.GetStream();
            }
        });
        var address = new Uri(page.Address);
        using var idle = new TcpClient();
        using var closed = new TcpClient();
        await idle.ConnectAsync(IPAddress.Loopback, address.Port);
        await closed.ConnectAsync(IPAddress.Loopback, address.Port);
        await disconnected.Task.WaitAsync(TimeSpan.FromSeconds(10));
        if (page.Received) throw new Exception("An empty client counted as navigation.");

        using var http = new HttpClient(new HttpClientHandler { UseProxy = false }) { Timeout = TimeSpan.FromSeconds(10) };
        using var response = await http.GetAsync(page.Address);
        var body = await response.Content.ReadAsStringAsync();
        if (response.StatusCode != HttpStatusCode.OK || page.Requests != 1 ||
            response.Headers.CacheControl?.NoStore != true || !body.Contains("Optimus isolated smoke page"))
            throw new Exception("The following loopback GET did not return the smoke page.");
    }
}
