include $(TOPDIR)/rules.mk
PKG_NAME:=prowrt-client-traffic
PKG_VERSION:=1.0.0
PKG_RELEASE:=1
PKG_LICENSE:=MIT
include $(INCLUDE_DIR)/package.mk

define Package/prowrt-client-traffic
  SECTION:=net
  CATEGORY:=Network
  TITLE:=Shared nlbwmon client byte rates and scope settings
  DEPENDS:=+lua +luci-lib-jsonc +luci-lib-nixio +luci-compat +luci-base +nlbwmon +coreutils-timeout +ip-full
  PKGARCH:=all
endef

define Package/prowrt-client-traffic/conffiles
/etc/config/prowrt_traffic
endef

define Build/Compile
endef

define Package/prowrt-client-traffic/install
	$(CP) ./root/. $(1)/
	$(INSTALL_DIR) $(1)/www/luci-static/resources/view
	$(CP) ./htdocs/luci-static/resources/view/. $(1)/www/luci-static/resources/view/
endef
$(eval $(call BuildPackage,prowrt-client-traffic))
