module("luci.controller.oaf", package.seeall)

function index()
    entry({"admin", "services", "oaf"}, firstchild(), _("App Filter"), 20).dependent = true
    -- Preserve the historical QuickStart/iStore URL without a second menu item.
    entry({"admin", "services", "appfilter"}, alias("admin", "services", "oaf"), nil).leaf = true
end
