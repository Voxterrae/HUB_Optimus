using System.Net;
using System.Text.Json;
using Optimus.Core;
using Optimus.Search;

// Local laboratory adapter: the same SearchServer and authenticated native
// client already used by the product. No browser-facing API or web fallback.
using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(20));
BridgeReply reply;
var exitCode = 3;
DirectoryInfo? profile = null;
try
{
    var buffer = new char[501];
    var count = await Console.In.ReadBlockAsync(buffer.AsMemory(), deadline.Token);
    var query = new string(buffer, 0, count);
    if (!SearchValidation.ValidQuery(query))
    {
        reply = Failure("invalid-query", "Escribe una consulta de 1 a 500 caracteres sin caracteres de control.");
        exitCode = 2;
    }
    else
    {
        var catalog = await CatalogStore.LoadAsync(
            Path.Combine(AppContext.BaseDirectory, "catalog", "public-pilot-v0.1.json"), deadline.Token);
        var index = new LocalSearchIndex(catalog);
        profile = Directory.CreateTempSubdirectory("optimus-local-index-");
        if (!OperatingSystem.IsWindows())
            File.SetUnixFileMode(profile.FullName, UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute);
        var token = await TokenStore.LoadOrCreateAsync(
            Path.Combine(profile.FullName, "Optimus", "Search", "service.token"), deadline.Token);
        // Bind before connecting; if an independent listener occupies this port,
        // the attempt fails closed. Never attach to or terminate that listener.
        await using (var host = await SearchServer.StartAsync(new(17831, token), index, cancellationToken: deadline.Token))
        using (var client = new HttpClient(new HttpClientHandler
        {
            UseProxy = false, AllowAutoRedirect = false, UseCookies = false
        }))
        using (var launcher = new SearchHostLauncher(client, profile.FullName, profile.FullName))
        {
            var connection = await launcher.ConnectAsync(null, deadline.Token);
            if (connection.Error is not null || launcher.OwnsProcess)
                reply = Failure("unavailable", "No se pudo verificar el servicio de índice local.");
            else
            {
                var response = await new OptimusSearchService(client).SearchAsync(
                    query, Array.Empty<Bookmark>(),
                    connection.Target with { Scope = OptimusSearchScope.Index }, deadline.Token);
                if (response.Error is not null)
                    reply = Failure("unavailable", "La consulta al índice local no pudo completarse.");
                else
                {
                    reply = new("ok", response.Provider, index.DocumentCount, response.Results, null);
                    exitCode = 0;
                }
            }
        }
    }
}
catch (Exception)
{
    // Do not serialize exception text, query, token, or profile path.
    reply = Failure("unavailable", "El índice local no está disponible. Comprueba el laboratorio.");
    exitCode = 3;
}
finally
{
    if (profile is not null)
    {
        try { profile.Delete(recursive: true); }
        catch (Exception)
        {
            reply = Failure("unavailable", "No se pudo confirmar la limpieza del perfil temporal.");
            exitCode = 3;
        }
    }
}
Console.WriteLine(JsonSerializer.Serialize(reply, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
return exitCode;

static BridgeReply Failure(string status, string message) =>
    new(status, "Índice Optimus", 0, Array.Empty<Optimus.Core.SearchResult>(), message);

internal sealed record BridgeReply(string Status, string Provider, int IndexedDocuments,
    IReadOnlyList<Optimus.Core.SearchResult> Results, string? Error);
