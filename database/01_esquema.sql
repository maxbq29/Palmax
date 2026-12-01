-- Palmax ERP - Script de creación de tablas (SQL Server)
-- Generado a partir de los modelos SQLAlchemy: python -m app.seed --ddl

CREATE TABLE [COMNivelAutorizacion] (
	[intCOMNivelAutorizacionKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 1, 
	[decMontoMinimo] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decMontoMaximo] NUMERIC(18, 2) NULL, 
	[bitResponsableCentroCosto] BIT NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMNivelAutorizacion] PRIMARY KEY ([intCOMNivelAutorizacionKey]), 
	CONSTRAINT [UQ_COMNivelAutorizacion_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [COMPrioridad] (
	[intCOMPrioridadKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(50) NOT NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMPrioridad] PRIMARY KEY ([intCOMPrioridadKey]), 
	CONSTRAINT [UQ_COMPrioridad_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [COMTipoCompra] (
	[intCOMTipoCompraKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(3) NOT NULL, 
	[vchNombre] VARCHAR(50) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMTipoCompra] PRIMARY KEY ([intCOMTipoCompraKey]), 
	CONSTRAINT [UQ_COMTipoCompra_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENBanco] (
	[intGENBancoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENBanco] PRIMARY KEY ([intGENBancoKey]), 
	CONSTRAINT [UQ_GENBanco_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENCondicionPago] (
	[intGENCondicionPagoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[intDiasCredito] INTEGER NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENCondicionPago] PRIMARY KEY ([intGENCondicionPagoKey]), 
	CONSTRAINT [UQ_GENCondicionPago_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENDepartamento] (
	[intGENDepartamentoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENDepartamento] PRIMARY KEY ([intGENDepartamentoKey]), 
	CONSTRAINT [UQ_GENDepartamento_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENEstatus] (
	[intGENEstatusKey] INTEGER NOT NULL IDENTITY, 
	[vchDocumento] VARCHAR(10) NOT NULL, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(50) NOT NULL, 
	[vchColor] VARCHAR(20) NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENEstatus] PRIMARY KEY ([intGENEstatusKey]), 
	CONSTRAINT [UQ_GENEstatus_vchDocumento_vchClave] UNIQUE ([vchDocumento], [vchClave])
);
GO

CREATE TABLE [GENFolio] (
	[intGENFolioKey] INTEGER NOT NULL IDENTITY, 
	[vchDocumento] VARCHAR(10) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[vchPrefijo] VARCHAR(10) NOT NULL, 
	[intConsecutivo] INTEGER NOT NULL DEFAULT 0, 
	[intLongitud] INTEGER NOT NULL DEFAULT 6, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENFolio] PRIMARY KEY ([intGENFolioKey]), 
	CONSTRAINT [UQ_GENFolio_vchDocumento] UNIQUE ([vchDocumento])
);
GO

CREATE TABLE [GENFormaPago] (
	[intGENFormaPagoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENFormaPago] PRIMARY KEY ([intGENFormaPagoKey]), 
	CONSTRAINT [UQ_GENFormaPago_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENMoneda] (
	[intGENMonedaKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(3) NOT NULL, 
	[vchNombre] VARCHAR(50) NOT NULL, 
	[vchSimbolo] VARCHAR(5) NOT NULL, 
	[bitMonedaBase] BIT NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENMoneda] PRIMARY KEY ([intGENMonedaKey]), 
	CONSTRAINT [UQ_GENMoneda_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENPais] (
	[intGENPaisKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(3) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENPais] PRIMARY KEY ([intGENPaisKey]), 
	CONSTRAINT [UQ_GENPais_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENParametro] (
	[intGENParametroKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(50) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[vchValor] VARCHAR(250) NOT NULL, 
	[vchDescripcion] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENParametro] PRIMARY KEY ([intGENParametroKey]), 
	CONSTRAINT [UQ_GENParametro_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENTipoProveedor] (
	[intGENTipoProveedorKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENTipoProveedor] PRIMARY KEY ([intGENTipoProveedorKey]), 
	CONSTRAINT [UQ_GENTipoProveedor_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENTipoUbicacion] (
	[intGENTipoUbicacionKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENTipoUbicacion] PRIMARY KEY ([intGENTipoUbicacionKey]), 
	CONSTRAINT [UQ_GENTipoUbicacion_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [GENUnidadMedida] (
	[intGENUnidadMedidaKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(10) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[vchClaveSAT] VARCHAR(10) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENUnidadMedida] PRIMARY KEY ([intGENUnidadMedidaKey]), 
	CONSTRAINT [UQ_GENUnidadMedida_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [INVFamiliaMaterial] (
	[intINVFamiliaMaterialKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVFamiliaMaterial] PRIMARY KEY ([intINVFamiliaMaterialKey]), 
	CONSTRAINT [UQ_INVFamiliaMaterial_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [INVTipoMovimiento] (
	[intINVTipoMovimientoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[intNaturaleza] INTEGER NOT NULL DEFAULT 1, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVTipoMovimiento] PRIMARY KEY ([intINVTipoMovimientoKey]), 
	CONSTRAINT [UQ_INVTipoMovimiento_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [PTOCuentaContable] (
	[intPTOCuentaContableKey] INTEGER NOT NULL IDENTITY, 
	[vchCuenta] VARCHAR(30) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[intPTOCuentaContablePadreLink] INTEGER NULL, 
	[intNivel] INTEGER NOT NULL DEFAULT 1, 
	[bitAfectable] BIT NOT NULL DEFAULT 1, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTOCuentaContable] PRIMARY KEY ([intPTOCuentaContableKey]), 
	CONSTRAINT [UQ_PTOCuentaContable_vchCuenta] UNIQUE ([vchCuenta]), 
	CONSTRAINT [FK_PTOCuentaContable_intPTOCuentaContablePadreLink] FOREIGN KEY([intPTOCuentaContablePadreLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_PTOCuentaContable_intPTOCuentaContablePadreLink] ON [PTOCuentaContable] ([intPTOCuentaContablePadreLink]);
GO

CREATE TABLE [SEGModulo] (
	[intSEGModuloKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(10) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[vchIcono] VARCHAR(50) NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGModulo] PRIMARY KEY ([intSEGModuloKey]), 
	CONSTRAINT [UQ_SEGModulo_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [SEGPerfil] (
	[intSEGPerfilKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(30) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[vchDescripcion] VARCHAR(250) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGPerfil] PRIMARY KEY ([intSEGPerfilKey]), 
	CONSTRAINT [UQ_SEGPerfil_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [SEGPermiso] (
	[intSEGPermisoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(30) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitEspecial] BIT NOT NULL DEFAULT 0, 
	[intOrden] INTEGER NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGPermiso] PRIMARY KEY ([intSEGPermisoKey]), 
	CONSTRAINT [UQ_SEGPermiso_vchClave] UNIQUE ([vchClave])
);
GO

CREATE TABLE [COMServicio] (
	[intCOMServicioKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(30) NOT NULL, 
	[vchNombre] VARCHAR(200) NOT NULL, 
	[vchDescripcion] VARCHAR(500) NULL, 
	[intGENUnidadMedidaLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMServicio] PRIMARY KEY ([intCOMServicioKey]), 
	CONSTRAINT [UQ_COMServicio_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_COMServicio_intGENUnidadMedidaLink] FOREIGN KEY([intGENUnidadMedidaLink]) REFERENCES [GENUnidadMedida] ([intGENUnidadMedidaKey]), 
	CONSTRAINT [FK_COMServicio_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_COMServicio_intGENUnidadMedidaLink] ON [COMServicio] ([intGENUnidadMedidaLink]);
GO

CREATE INDEX [IX_COMServicio_intPTOCuentaContableLink] ON [COMServicio] ([intPTOCuentaContableLink]);
GO

CREATE TABLE [GENEstado] (
	[intGENEstadoKey] INTEGER NOT NULL IDENTITY, 
	[intGENPaisLink] INTEGER NOT NULL, 
	[vchClave] VARCHAR(10) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENEstado] PRIMARY KEY ([intGENEstadoKey]), 
	CONSTRAINT [UQ_GENEstado_intGENPaisLink_vchClave] UNIQUE ([intGENPaisLink], [vchClave]), 
	CONSTRAINT [FK_GENEstado_intGENPaisLink] FOREIGN KEY([intGENPaisLink]) REFERENCES [GENPais] ([intGENPaisKey])
);
GO

CREATE INDEX [IX_GENEstado_intGENPaisLink] ON [GENEstado] ([intGENPaisLink]);
GO

CREATE TABLE [GENTipoCambio] (
	[intGENTipoCambioKey] INTEGER NOT NULL IDENTITY, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[dteFecha] DATETIME NOT NULL, 
	[decTipoCambio] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[vchFuente] VARCHAR(50) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENTipoCambio] PRIMARY KEY ([intGENTipoCambioKey]), 
	CONSTRAINT [UQ_GENTipoCambio_intGENMonedaLink_dteFecha] UNIQUE ([intGENMonedaLink], [dteFecha]), 
	CONSTRAINT [FK_GENTipoCambio_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey])
);
GO

CREATE INDEX [IX_GENTipoCambio_intGENMonedaLink] ON [GENTipoCambio] ([intGENMonedaLink]);
GO

CREATE TABLE [INVMaterial] (
	[intINVMaterialKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(30) NOT NULL, 
	[vchNombre] VARCHAR(200) NOT NULL, 
	[vchDescripcion] VARCHAR(500) NULL, 
	[intINVFamiliaMaterialLink] INTEGER NOT NULL, 
	[intGENUnidadMedidaLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NULL, 
	[decStockMinimo] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decStockMaximo] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[bitInventariable] BIT NOT NULL DEFAULT 1, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVMaterial] PRIMARY KEY ([intINVMaterialKey]), 
	CONSTRAINT [UQ_INVMaterial_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_INVMaterial_intINVFamiliaMaterialLink] FOREIGN KEY([intINVFamiliaMaterialLink]) REFERENCES [INVFamiliaMaterial] ([intINVFamiliaMaterialKey]), 
	CONSTRAINT [FK_INVMaterial_intGENUnidadMedidaLink] FOREIGN KEY([intGENUnidadMedidaLink]) REFERENCES [GENUnidadMedida] ([intGENUnidadMedidaKey]), 
	CONSTRAINT [FK_INVMaterial_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_INVMaterial_intGENUnidadMedidaLink] ON [INVMaterial] ([intGENUnidadMedidaLink]);
GO

CREATE INDEX [IX_INVMaterial_intINVFamiliaMaterialLink] ON [INVMaterial] ([intINVFamiliaMaterialLink]);
GO

CREATE INDEX [IX_INVMaterial_intPTOCuentaContableLink] ON [INVMaterial] ([intPTOCuentaContableLink]);
GO

CREATE TABLE [SEGUsuario] (
	[intSEGUsuarioKey] INTEGER NOT NULL IDENTITY, 
	[vchUsuario] VARCHAR(50) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[vchCorreo] VARCHAR(150) NULL, 
	[vchContrasenaHash] VARCHAR(200) NOT NULL, 
	[intGENDepartamentoLink] INTEGER NULL, 
	[bitCambiarContrasena] BIT NOT NULL DEFAULT 0, 
	[dtmUltimoAcceso] DATETIME2(0) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGUsuario] PRIMARY KEY ([intSEGUsuarioKey]), 
	CONSTRAINT [UQ_SEGUsuario_vchUsuario] UNIQUE ([vchUsuario]), 
	CONSTRAINT [FK_SEGUsuario_intGENDepartamentoLink] FOREIGN KEY([intGENDepartamentoLink]) REFERENCES [GENDepartamento] ([intGENDepartamentoKey])
);
GO

CREATE INDEX [IX_SEGUsuario_intGENDepartamentoLink] ON [SEGUsuario] ([intGENDepartamentoLink]);
GO

CREATE TABLE [SEGVentana] (
	[intSEGVentanaKey] INTEGER NOT NULL IDENTITY, 
	[intSEGModuloLink] INTEGER NOT NULL, 
	[vchClave] VARCHAR(60) NOT NULL, 
	[vchNombre] VARCHAR(100) NOT NULL, 
	[vchRuta] VARCHAR(150) NOT NULL, 
	[vchIcono] VARCHAR(50) NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 0, 
	[bitMenu] BIT NOT NULL DEFAULT 1, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGVentana] PRIMARY KEY ([intSEGVentanaKey]), 
	CONSTRAINT [FK_SEGVentana_intSEGModuloLink] FOREIGN KEY([intSEGModuloLink]) REFERENCES [SEGModulo] ([intSEGModuloKey]), 
	CONSTRAINT [UQ_SEGVentana_vchClave] UNIQUE ([vchClave])
);
GO

CREATE INDEX [IX_SEGVentana_intSEGModuloLink] ON [SEGVentana] ([intSEGModuloLink]);
GO

CREATE TABLE [COMMastProveedor] (
	[intCOMMastProveedorKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchRazonSocial] VARCHAR(250) NOT NULL, 
	[vchNombreComercial] VARCHAR(250) NULL, 
	[vchRFC] VARCHAR(20) NOT NULL, 
	[intGENTipoProveedorLink] INTEGER NOT NULL, 
	[intGENPaisLink] INTEGER NOT NULL, 
	[intGENEstadoLink] INTEGER NULL, 
	[vchCiudad] VARCHAR(100) NULL, 
	[vchDireccion] VARCHAR(300) NULL, 
	[vchCodigoPostal] VARCHAR(10) NULL, 
	[vchTelefono] VARCHAR(30) NULL, 
	[vchCorreo] VARCHAR(150) NULL, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[intGENCondicionPagoLink] INTEGER NOT NULL, 
	[intGENFormaPagoLink] INTEGER NULL, 
	[vchObservaciones] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMMastProveedor] PRIMARY KEY ([intCOMMastProveedorKey]), 
	CONSTRAINT [UQ_COMMastProveedor_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_COMMastProveedor_intGENTipoProveedorLink] FOREIGN KEY([intGENTipoProveedorLink]) REFERENCES [GENTipoProveedor] ([intGENTipoProveedorKey]), 
	CONSTRAINT [FK_COMMastProveedor_intGENPaisLink] FOREIGN KEY([intGENPaisLink]) REFERENCES [GENPais] ([intGENPaisKey]), 
	CONSTRAINT [FK_COMMastProveedor_intGENEstadoLink] FOREIGN KEY([intGENEstadoLink]) REFERENCES [GENEstado] ([intGENEstadoKey]), 
	CONSTRAINT [FK_COMMastProveedor_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey]), 
	CONSTRAINT [FK_COMMastProveedor_intGENCondicionPagoLink] FOREIGN KEY([intGENCondicionPagoLink]) REFERENCES [GENCondicionPago] ([intGENCondicionPagoKey]), 
	CONSTRAINT [FK_COMMastProveedor_intGENFormaPagoLink] FOREIGN KEY([intGENFormaPagoLink]) REFERENCES [GENFormaPago] ([intGENFormaPagoKey])
);
GO

CREATE INDEX [IX_COMMastProveedor_intGENCondicionPagoLink] ON [COMMastProveedor] ([intGENCondicionPagoLink]);
GO

CREATE INDEX [IX_COMMastProveedor_intGENEstadoLink] ON [COMMastProveedor] ([intGENEstadoLink]);
GO

CREATE INDEX [IX_COMMastProveedor_intGENFormaPagoLink] ON [COMMastProveedor] ([intGENFormaPagoLink]);
GO

CREATE INDEX [IX_COMMastProveedor_intGENMonedaLink] ON [COMMastProveedor] ([intGENMonedaLink]);
GO

CREATE INDEX [IX_COMMastProveedor_intGENPaisLink] ON [COMMastProveedor] ([intGENPaisLink]);
GO

CREATE INDEX [IX_COMMastProveedor_intGENTipoProveedorLink] ON [COMMastProveedor] ([intGENTipoProveedorLink]);
GO

CREATE TABLE [COMNivelAutorizacionUsuario] (
	[intCOMNivelAutorizacionUsuarioKey] INTEGER NOT NULL IDENTITY, 
	[intCOMNivelAutorizacionLink] INTEGER NOT NULL, 
	[intSEGUsuarioLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMNivelAutorizacionUsuario] PRIMARY KEY ([intCOMNivelAutorizacionUsuarioKey]), 
	CONSTRAINT [UQ_COMNivelAutorizacionUsuario_intCOMNivelAutorizacionLink_intSEGUsuarioLink] UNIQUE ([intCOMNivelAutorizacionLink], [intSEGUsuarioLink]), 
	CONSTRAINT [FK_COMNivelAutorizacionUsuario_intCOMNivelAutorizacionLink] FOREIGN KEY([intCOMNivelAutorizacionLink]) REFERENCES [COMNivelAutorizacion] ([intCOMNivelAutorizacionKey]), 
	CONSTRAINT [FK_COMNivelAutorizacionUsuario_intSEGUsuarioLink] FOREIGN KEY([intSEGUsuarioLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey])
);
GO

CREATE INDEX [IX_COMNivelAutorizacionUsuario_intCOMNivelAutorizacionLink] ON [COMNivelAutorizacionUsuario] ([intCOMNivelAutorizacionLink]);
GO

CREATE INDEX [IX_COMNivelAutorizacionUsuario_intSEGUsuarioLink] ON [COMNivelAutorizacionUsuario] ([intSEGUsuarioLink]);
GO

CREATE TABLE [GENBitacora] (
	[bigGENBitacoraKey] BIGINT NOT NULL IDENTITY, 
	[vchDocumento] VARCHAR(10) NOT NULL, 
	[intDocumentoLink] INTEGER NOT NULL, 
	[vchAccion] VARCHAR(30) NOT NULL, 
	[vchEstatusAnterior] VARCHAR(20) NULL, 
	[vchEstatusNuevo] VARCHAR(20) NULL, 
	[vchComentario] VARCHAR(1000) NULL, 
	[intSEGUsuarioLink] INTEGER NULL, 
	[dtmFecha] DATETIME2(0) NOT NULL, 
	CONSTRAINT [PK_GENBitacora] PRIMARY KEY ([bigGENBitacoraKey]), 
	CONSTRAINT [FK_GENBitacora_intSEGUsuarioLink] FOREIGN KEY([intSEGUsuarioLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey])
);
GO

CREATE INDEX [IX_GENBitacora_vchDocumento_intDocumentoLink] ON [GENBitacora] ([vchDocumento], [intDocumentoLink]);
GO

CREATE TABLE [GENUbicacion] (
	[intGENUbicacionKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[intGENTipoUbicacionLink] INTEGER NOT NULL, 
	[intGENEstadoLink] INTEGER NULL, 
	[vchDireccion] VARCHAR(300) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_GENUbicacion] PRIMARY KEY ([intGENUbicacionKey]), 
	CONSTRAINT [UQ_GENUbicacion_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_GENUbicacion_intGENTipoUbicacionLink] FOREIGN KEY([intGENTipoUbicacionLink]) REFERENCES [GENTipoUbicacion] ([intGENTipoUbicacionKey]), 
	CONSTRAINT [FK_GENUbicacion_intGENEstadoLink] FOREIGN KEY([intGENEstadoLink]) REFERENCES [GENEstado] ([intGENEstadoKey])
);
GO

CREATE INDEX [IX_GENUbicacion_intGENEstadoLink] ON [GENUbicacion] ([intGENEstadoLink]);
GO

CREATE INDEX [IX_GENUbicacion_intGENTipoUbicacionLink] ON [GENUbicacion] ([intGENTipoUbicacionLink]);
GO

CREATE TABLE [PTOUsuarioCuentaContable] (
	[intPTOUsuarioCuentaContableKey] INTEGER NOT NULL IDENTITY, 
	[intSEGUsuarioLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTOUsuarioCuentaContable] PRIMARY KEY ([intPTOUsuarioCuentaContableKey]), 
	CONSTRAINT [UQ_PTOUsuarioCuentaContable_intSEGUsuarioLink_intPTOCuentaContableLink] UNIQUE ([intSEGUsuarioLink], [intPTOCuentaContableLink]), 
	CONSTRAINT [FK_PTOUsuarioCuentaContable_intSEGUsuarioLink] FOREIGN KEY([intSEGUsuarioLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_PTOUsuarioCuentaContable_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_PTOUsuarioCuentaContable_intPTOCuentaContableLink] ON [PTOUsuarioCuentaContable] ([intPTOCuentaContableLink]);
GO

CREATE INDEX [IX_PTOUsuarioCuentaContable_intSEGUsuarioLink] ON [PTOUsuarioCuentaContable] ([intSEGUsuarioLink]);
GO

CREATE TABLE [SEGPerfilPermiso] (
	[intSEGPerfilPermisoKey] INTEGER NOT NULL IDENTITY, 
	[intSEGPerfilLink] INTEGER NOT NULL, 
	[intSEGVentanaLink] INTEGER NOT NULL, 
	[intSEGPermisoLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGPerfilPermiso] PRIMARY KEY ([intSEGPerfilPermisoKey]), 
	CONSTRAINT [UQ_SEGPerfilPermiso_intSEGPerfilLink_intSEGVentanaLink_intSEGPermisoLink] UNIQUE ([intSEGPerfilLink], [intSEGVentanaLink], [intSEGPermisoLink]), 
	CONSTRAINT [FK_SEGPerfilPermiso_intSEGPerfilLink] FOREIGN KEY([intSEGPerfilLink]) REFERENCES [SEGPerfil] ([intSEGPerfilKey]), 
	CONSTRAINT [FK_SEGPerfilPermiso_intSEGVentanaLink] FOREIGN KEY([intSEGVentanaLink]) REFERENCES [SEGVentana] ([intSEGVentanaKey]), 
	CONSTRAINT [FK_SEGPerfilPermiso_intSEGPermisoLink] FOREIGN KEY([intSEGPermisoLink]) REFERENCES [SEGPermiso] ([intSEGPermisoKey])
);
GO

CREATE INDEX [IX_SEGPerfilPermiso_intSEGPerfilLink] ON [SEGPerfilPermiso] ([intSEGPerfilLink]);
GO

CREATE INDEX [IX_SEGPerfilPermiso_intSEGPermisoLink] ON [SEGPerfilPermiso] ([intSEGPermisoLink]);
GO

CREATE INDEX [IX_SEGPerfilPermiso_intSEGVentanaLink] ON [SEGPerfilPermiso] ([intSEGVentanaLink]);
GO

CREATE TABLE [SEGUsuarioPerfil] (
	[intSEGUsuarioPerfilKey] INTEGER NOT NULL IDENTITY, 
	[intSEGUsuarioLink] INTEGER NOT NULL, 
	[intSEGPerfilLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGUsuarioPerfil] PRIMARY KEY ([intSEGUsuarioPerfilKey]), 
	CONSTRAINT [UQ_SEGUsuarioPerfil_intSEGUsuarioLink] UNIQUE ([intSEGUsuarioLink]), 
	CONSTRAINT [FK_SEGUsuarioPerfil_intSEGUsuarioLink] FOREIGN KEY([intSEGUsuarioLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_SEGUsuarioPerfil_intSEGPerfilLink] FOREIGN KEY([intSEGPerfilLink]) REFERENCES [SEGPerfil] ([intSEGPerfilKey])
);
GO

CREATE INDEX [IX_SEGUsuarioPerfil_intSEGPerfilLink] ON [SEGUsuarioPerfil] ([intSEGPerfilLink]);
GO

CREATE TABLE [SEGVentanaPermiso] (
	[intSEGVentanaPermisoKey] INTEGER NOT NULL IDENTITY, 
	[intSEGVentanaLink] INTEGER NOT NULL, 
	[intSEGPermisoLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_SEGVentanaPermiso] PRIMARY KEY ([intSEGVentanaPermisoKey]), 
	CONSTRAINT [UQ_SEGVentanaPermiso_intSEGVentanaLink_intSEGPermisoLink] UNIQUE ([intSEGVentanaLink], [intSEGPermisoLink]), 
	CONSTRAINT [FK_SEGVentanaPermiso_intSEGVentanaLink] FOREIGN KEY([intSEGVentanaLink]) REFERENCES [SEGVentana] ([intSEGVentanaKey]), 
	CONSTRAINT [FK_SEGVentanaPermiso_intSEGPermisoLink] FOREIGN KEY([intSEGPermisoLink]) REFERENCES [SEGPermiso] ([intSEGPermisoKey])
);
GO

CREATE INDEX [IX_SEGVentanaPermiso_intSEGPermisoLink] ON [SEGVentanaPermiso] ([intSEGPermisoLink]);
GO

CREATE INDEX [IX_SEGVentanaPermiso_intSEGVentanaLink] ON [SEGVentanaPermiso] ([intSEGVentanaLink]);
GO

CREATE TABLE [COMDetProveedorContacto] (
	[intCOMDetProveedorContactoKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastProveedorLink] INTEGER NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[vchPuesto] VARCHAR(100) NULL, 
	[vchTelefono] VARCHAR(30) NULL, 
	[vchCorreo] VARCHAR(150) NULL, 
	[bitPrincipal] BIT NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetProveedorContacto] PRIMARY KEY ([intCOMDetProveedorContactoKey]), 
	CONSTRAINT [FK_COMDetProveedorContacto_intCOMMastProveedorLink] FOREIGN KEY([intCOMMastProveedorLink]) REFERENCES [COMMastProveedor] ([intCOMMastProveedorKey])
);
GO

CREATE INDEX [IX_COMDetProveedorContacto_intCOMMastProveedorLink] ON [COMDetProveedorContacto] ([intCOMMastProveedorLink]);
GO

CREATE TABLE [COMDetProveedorCuenta] (
	[intCOMDetProveedorCuentaKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastProveedorLink] INTEGER NOT NULL, 
	[intGENBancoLink] INTEGER NOT NULL, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[vchCuenta] VARCHAR(30) NULL, 
	[vchClabe] VARCHAR(18) NULL, 
	[vchSwift] VARCHAR(15) NULL, 
	[bitPrincipal] BIT NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetProveedorCuenta] PRIMARY KEY ([intCOMDetProveedorCuentaKey]), 
	CONSTRAINT [FK_COMDetProveedorCuenta_intCOMMastProveedorLink] FOREIGN KEY([intCOMMastProveedorLink]) REFERENCES [COMMastProveedor] ([intCOMMastProveedorKey]), 
	CONSTRAINT [FK_COMDetProveedorCuenta_intGENBancoLink] FOREIGN KEY([intGENBancoLink]) REFERENCES [GENBanco] ([intGENBancoKey]), 
	CONSTRAINT [FK_COMDetProveedorCuenta_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey])
);
GO

CREATE INDEX [IX_COMDetProveedorCuenta_intCOMMastProveedorLink] ON [COMDetProveedorCuenta] ([intCOMMastProveedorLink]);
GO

CREATE INDEX [IX_COMDetProveedorCuenta_intGENBancoLink] ON [COMDetProveedorCuenta] ([intGENBancoLink]);
GO

CREATE INDEX [IX_COMDetProveedorCuenta_intGENMonedaLink] ON [COMDetProveedorCuenta] ([intGENMonedaLink]);
GO

CREATE TABLE [INVAlmacen] (
	[intINVAlmacenKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[intGENUbicacionLink] INTEGER NOT NULL, 
	[intSEGUsuarioResponsableLink] INTEGER NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVAlmacen] PRIMARY KEY ([intINVAlmacenKey]), 
	CONSTRAINT [UQ_INVAlmacen_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_INVAlmacen_intGENUbicacionLink] FOREIGN KEY([intGENUbicacionLink]) REFERENCES [GENUbicacion] ([intGENUbicacionKey]), 
	CONSTRAINT [FK_INVAlmacen_intSEGUsuarioResponsableLink] FOREIGN KEY([intSEGUsuarioResponsableLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey])
);
GO

CREATE INDEX [IX_INVAlmacen_intGENUbicacionLink] ON [INVAlmacen] ([intGENUbicacionLink]);
GO

CREATE INDEX [IX_INVAlmacen_intSEGUsuarioResponsableLink] ON [INVAlmacen] ([intSEGUsuarioResponsableLink]);
GO

CREATE TABLE [PTOCentroCosto] (
	[intPTOCentroCostoKey] INTEGER NOT NULL IDENTITY, 
	[vchClave] VARCHAR(20) NOT NULL, 
	[vchNombre] VARCHAR(150) NOT NULL, 
	[intSEGUsuarioResponsableLink] INTEGER NOT NULL, 
	[intGENDepartamentoLink] INTEGER NULL, 
	[intGENUbicacionLink] INTEGER NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTOCentroCosto] PRIMARY KEY ([intPTOCentroCostoKey]), 
	CONSTRAINT [UQ_PTOCentroCosto_vchClave] UNIQUE ([vchClave]), 
	CONSTRAINT [FK_PTOCentroCosto_intSEGUsuarioResponsableLink] FOREIGN KEY([intSEGUsuarioResponsableLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_PTOCentroCosto_intGENDepartamentoLink] FOREIGN KEY([intGENDepartamentoLink]) REFERENCES [GENDepartamento] ([intGENDepartamentoKey]), 
	CONSTRAINT [FK_PTOCentroCosto_intGENUbicacionLink] FOREIGN KEY([intGENUbicacionLink]) REFERENCES [GENUbicacion] ([intGENUbicacionKey])
);
GO

CREATE INDEX [IX_PTOCentroCosto_intGENDepartamentoLink] ON [PTOCentroCosto] ([intGENDepartamentoLink]);
GO

CREATE INDEX [IX_PTOCentroCosto_intGENUbicacionLink] ON [PTOCentroCosto] ([intGENUbicacionLink]);
GO

CREATE INDEX [IX_PTOCentroCosto_intSEGUsuarioResponsableLink] ON [PTOCentroCosto] ([intSEGUsuarioResponsableLink]);
GO

CREATE TABLE [COMMastRequisicion] (
	[intCOMMastRequisicionKey] INTEGER NOT NULL IDENTITY, 
	[vchFolio] VARCHAR(20) NOT NULL, 
	[dteFecha] DATETIME NOT NULL, 
	[dteFechaRequerida] DATETIME NULL, 
	[intCOMTipoCompraLink] INTEGER NOT NULL, 
	[intCOMPrioridadLink] INTEGER NOT NULL, 
	[intPTOCentroCostoLink] INTEGER NOT NULL, 
	[intGENUbicacionLink] INTEGER NOT NULL, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[decTipoCambio] NUMERIC(18, 6) NOT NULL DEFAULT 1, 
	[intSEGUsuarioSolicitanteLink] INTEGER NOT NULL, 
	[vchJustificacion] VARCHAR(1000) NULL, 
	[decTotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[intGENEstatusLink] INTEGER NOT NULL, 
	[intSEGUsuarioAutorizaLink] INTEGER NULL, 
	[dtmFechaAutoriza] DATETIME2(0) NULL, 
	[vchMotivoRechazo] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMMastRequisicion] PRIMARY KEY ([intCOMMastRequisicionKey]), 
	CONSTRAINT [UQ_COMMastRequisicion_vchFolio] UNIQUE ([vchFolio]), 
	CONSTRAINT [FK_COMMastRequisicion_intCOMTipoCompraLink] FOREIGN KEY([intCOMTipoCompraLink]) REFERENCES [COMTipoCompra] ([intCOMTipoCompraKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intCOMPrioridadLink] FOREIGN KEY([intCOMPrioridadLink]) REFERENCES [COMPrioridad] ([intCOMPrioridadKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intPTOCentroCostoLink] FOREIGN KEY([intPTOCentroCostoLink]) REFERENCES [PTOCentroCosto] ([intPTOCentroCostoKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intGENUbicacionLink] FOREIGN KEY([intGENUbicacionLink]) REFERENCES [GENUbicacion] ([intGENUbicacionKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intSEGUsuarioSolicitanteLink] FOREIGN KEY([intSEGUsuarioSolicitanteLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intGENEstatusLink] FOREIGN KEY([intGENEstatusLink]) REFERENCES [GENEstatus] ([intGENEstatusKey]), 
	CONSTRAINT [FK_COMMastRequisicion_intSEGUsuarioAutorizaLink] FOREIGN KEY([intSEGUsuarioAutorizaLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey])
);
GO

CREATE INDEX [IX_COMMastRequisicion_intCOMPrioridadLink] ON [COMMastRequisicion] ([intCOMPrioridadLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intCOMTipoCompraLink] ON [COMMastRequisicion] ([intCOMTipoCompraLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intGENEstatusLink] ON [COMMastRequisicion] ([intGENEstatusLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intGENMonedaLink] ON [COMMastRequisicion] ([intGENMonedaLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intGENUbicacionLink] ON [COMMastRequisicion] ([intGENUbicacionLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intPTOCentroCostoLink] ON [COMMastRequisicion] ([intPTOCentroCostoLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intSEGUsuarioAutorizaLink] ON [COMMastRequisicion] ([intSEGUsuarioAutorizaLink]);
GO

CREATE INDEX [IX_COMMastRequisicion_intSEGUsuarioSolicitanteLink] ON [COMMastRequisicion] ([intSEGUsuarioSolicitanteLink]);
GO

CREATE TABLE [INVExistencia] (
	[intINVExistenciaKey] INTEGER NOT NULL IDENTITY, 
	[intINVAlmacenLink] INTEGER NOT NULL, 
	[intINVMaterialLink] INTEGER NOT NULL, 
	[decCantidad] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decImporte] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[dtmUltimoMovimiento] DATETIME2(0) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVExistencia] PRIMARY KEY ([intINVExistenciaKey]), 
	CONSTRAINT [UQ_INVExistencia_intINVAlmacenLink_intINVMaterialLink] UNIQUE ([intINVAlmacenLink], [intINVMaterialLink]), 
	CONSTRAINT [FK_INVExistencia_intINVAlmacenLink] FOREIGN KEY([intINVAlmacenLink]) REFERENCES [INVAlmacen] ([intINVAlmacenKey]), 
	CONSTRAINT [FK_INVExistencia_intINVMaterialLink] FOREIGN KEY([intINVMaterialLink]) REFERENCES [INVMaterial] ([intINVMaterialKey])
);
GO

CREATE INDEX [IX_INVExistencia_intINVAlmacenLink] ON [INVExistencia] ([intINVAlmacenLink]);
GO

CREATE INDEX [IX_INVExistencia_intINVMaterialLink] ON [INVExistencia] ([intINVMaterialLink]);
GO

CREATE TABLE [PTOMastPresupuesto] (
	[intPTOMastPresupuestoKey] INTEGER NOT NULL IDENTITY, 
	[intAnio] INTEGER NOT NULL, 
	[intPTOCentroCostoLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NOT NULL, 
	[decMontoAnual] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[vchComentario] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTOMastPresupuesto] PRIMARY KEY ([intPTOMastPresupuestoKey]), 
	CONSTRAINT [UQ_PTOMastPresupuesto_intAnio_intPTOCentroCostoLink_intPTOCuentaContableLink] UNIQUE ([intAnio], [intPTOCentroCostoLink], [intPTOCuentaContableLink]), 
	CONSTRAINT [FK_PTOMastPresupuesto_intPTOCentroCostoLink] FOREIGN KEY([intPTOCentroCostoLink]) REFERENCES [PTOCentroCosto] ([intPTOCentroCostoKey]), 
	CONSTRAINT [FK_PTOMastPresupuesto_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_PTOMastPresupuesto_intPTOCentroCostoLink] ON [PTOMastPresupuesto] ([intPTOCentroCostoLink]);
GO

CREATE INDEX [IX_PTOMastPresupuesto_intPTOCuentaContableLink] ON [PTOMastPresupuesto] ([intPTOCuentaContableLink]);
GO

CREATE TABLE [PTOUsuarioCentroCosto] (
	[intPTOUsuarioCentroCostoKey] INTEGER NOT NULL IDENTITY, 
	[intSEGUsuarioLink] INTEGER NOT NULL, 
	[intPTOCentroCostoLink] INTEGER NOT NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTOUsuarioCentroCosto] PRIMARY KEY ([intPTOUsuarioCentroCostoKey]), 
	CONSTRAINT [UQ_PTOUsuarioCentroCosto_intSEGUsuarioLink_intPTOCentroCostoLink] UNIQUE ([intSEGUsuarioLink], [intPTOCentroCostoLink]), 
	CONSTRAINT [FK_PTOUsuarioCentroCosto_intSEGUsuarioLink] FOREIGN KEY([intSEGUsuarioLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_PTOUsuarioCentroCosto_intPTOCentroCostoLink] FOREIGN KEY([intPTOCentroCostoLink]) REFERENCES [PTOCentroCosto] ([intPTOCentroCostoKey])
);
GO

CREATE INDEX [IX_PTOUsuarioCentroCosto_intPTOCentroCostoLink] ON [PTOUsuarioCentroCosto] ([intPTOCentroCostoLink]);
GO

CREATE INDEX [IX_PTOUsuarioCentroCosto_intSEGUsuarioLink] ON [PTOUsuarioCentroCosto] ([intSEGUsuarioLink]);
GO

CREATE TABLE [COMDetRequisicion] (
	[intCOMDetRequisicionKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastRequisicionLink] INTEGER NOT NULL, 
	[intPartida] INTEGER NOT NULL, 
	[intINVMaterialLink] INTEGER NULL, 
	[intCOMServicioLink] INTEGER NULL, 
	[vchDescripcion] VARCHAR(500) NULL, 
	[intGENUnidadMedidaLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NOT NULL, 
	[decCantidad] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decPrecioEstimado] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[decImporte] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decCantidadOrdenada] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetRequisicion] PRIMARY KEY ([intCOMDetRequisicionKey]), 
	CONSTRAINT [FK_COMDetRequisicion_intCOMMastRequisicionLink] FOREIGN KEY([intCOMMastRequisicionLink]) REFERENCES [COMMastRequisicion] ([intCOMMastRequisicionKey]), 
	CONSTRAINT [FK_COMDetRequisicion_intINVMaterialLink] FOREIGN KEY([intINVMaterialLink]) REFERENCES [INVMaterial] ([intINVMaterialKey]), 
	CONSTRAINT [FK_COMDetRequisicion_intCOMServicioLink] FOREIGN KEY([intCOMServicioLink]) REFERENCES [COMServicio] ([intCOMServicioKey]), 
	CONSTRAINT [FK_COMDetRequisicion_intGENUnidadMedidaLink] FOREIGN KEY([intGENUnidadMedidaLink]) REFERENCES [GENUnidadMedida] ([intGENUnidadMedidaKey]), 
	CONSTRAINT [FK_COMDetRequisicion_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_COMDetRequisicion_intCOMMastRequisicionLink] ON [COMDetRequisicion] ([intCOMMastRequisicionLink]);
GO

CREATE INDEX [IX_COMDetRequisicion_intCOMServicioLink] ON [COMDetRequisicion] ([intCOMServicioLink]);
GO

CREATE INDEX [IX_COMDetRequisicion_intGENUnidadMedidaLink] ON [COMDetRequisicion] ([intGENUnidadMedidaLink]);
GO

CREATE INDEX [IX_COMDetRequisicion_intINVMaterialLink] ON [COMDetRequisicion] ([intINVMaterialLink]);
GO

CREATE INDEX [IX_COMDetRequisicion_intPTOCuentaContableLink] ON [COMDetRequisicion] ([intPTOCuentaContableLink]);
GO

CREATE TABLE [COMDetRequisicionCotizacion] (
	[intCOMDetRequisicionCotizacionKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastRequisicionLink] INTEGER NOT NULL, 
	[intCOMMastProveedorLink] INTEGER NOT NULL, 
	[dteFecha] DATETIME NOT NULL, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[decImporte] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[intDiasEntrega] INTEGER NULL, 
	[vchCondiciones] VARCHAR(500) NULL, 
	[vchArchivoNombre] VARCHAR(255) NULL, 
	[vchArchivoTipo] VARCHAR(100) NULL, 
	[vbnArchivo] IMAGE NULL, 
	[bitSeleccionada] BIT NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetRequisicionCotizacion] PRIMARY KEY ([intCOMDetRequisicionCotizacionKey]), 
	CONSTRAINT [FK_COMDetRequisicionCotizacion_intCOMMastRequisicionLink] FOREIGN KEY([intCOMMastRequisicionLink]) REFERENCES [COMMastRequisicion] ([intCOMMastRequisicionKey]), 
	CONSTRAINT [FK_COMDetRequisicionCotizacion_intCOMMastProveedorLink] FOREIGN KEY([intCOMMastProveedorLink]) REFERENCES [COMMastProveedor] ([intCOMMastProveedorKey]), 
	CONSTRAINT [FK_COMDetRequisicionCotizacion_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey])
);
GO

CREATE INDEX [IX_COMDetRequisicionCotizacion_intCOMMastProveedorLink] ON [COMDetRequisicionCotizacion] ([intCOMMastProveedorLink]);
GO

CREATE INDEX [IX_COMDetRequisicionCotizacion_intCOMMastRequisicionLink] ON [COMDetRequisicionCotizacion] ([intCOMMastRequisicionLink]);
GO

CREATE INDEX [IX_COMDetRequisicionCotizacion_intGENMonedaLink] ON [COMDetRequisicionCotizacion] ([intGENMonedaLink]);
GO

CREATE TABLE [PTODetPresupuesto] (
	[intPTODetPresupuestoKey] INTEGER NOT NULL IDENTITY, 
	[intPTOMastPresupuestoLink] INTEGER NOT NULL, 
	[intMes] INTEGER NOT NULL, 
	[decMonto] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_PTODetPresupuesto] PRIMARY KEY ([intPTODetPresupuestoKey]), 
	CONSTRAINT [UQ_PTODetPresupuesto_intPTOMastPresupuestoLink_intMes] UNIQUE ([intPTOMastPresupuestoLink], [intMes]), 
	CONSTRAINT [FK_PTODetPresupuesto_intPTOMastPresupuestoLink] FOREIGN KEY([intPTOMastPresupuestoLink]) REFERENCES [PTOMastPresupuesto] ([intPTOMastPresupuestoKey])
);
GO

CREATE INDEX [IX_PTODetPresupuesto_intPTOMastPresupuestoLink] ON [PTODetPresupuesto] ([intPTOMastPresupuestoLink]);
GO

CREATE TABLE [COMMastOrdenCompra] (
	[intCOMMastOrdenCompraKey] INTEGER NOT NULL IDENTITY, 
	[vchFolio] VARCHAR(20) NOT NULL, 
	[dteFecha] DATETIME NOT NULL, 
	[dteFechaEntrega] DATETIME NULL, 
	[intCOMTipoCompraLink] INTEGER NOT NULL, 
	[intCOMMastProveedorLink] INTEGER NOT NULL, 
	[intGENMonedaLink] INTEGER NOT NULL, 
	[decTipoCambio] NUMERIC(18, 6) NOT NULL DEFAULT 1, 
	[intGENCondicionPagoLink] INTEGER NOT NULL, 
	[intGENFormaPagoLink] INTEGER NULL, 
	[intGENUbicacionLink] INTEGER NOT NULL, 
	[intCOMDetRequisicionCotizacionLink] INTEGER NULL, 
	[intSEGUsuarioCompradorLink] INTEGER NOT NULL, 
	[vchObservaciones] VARCHAR(1000) NULL, 
	[decSubtotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decIVA] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decRetencionIVA] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decRetencionISR] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTotalMonedaBase] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[intGENEstatusLink] INTEGER NOT NULL, 
	[vchMotivoRechazo] VARCHAR(500) NULL, 
	[vchMotivoCancelacion] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMMastOrdenCompra] PRIMARY KEY ([intCOMMastOrdenCompraKey]), 
	CONSTRAINT [UQ_COMMastOrdenCompra_vchFolio] UNIQUE ([vchFolio]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intCOMTipoCompraLink] FOREIGN KEY([intCOMTipoCompraLink]) REFERENCES [COMTipoCompra] ([intCOMTipoCompraKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intCOMMastProveedorLink] FOREIGN KEY([intCOMMastProveedorLink]) REFERENCES [COMMastProveedor] ([intCOMMastProveedorKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intGENMonedaLink] FOREIGN KEY([intGENMonedaLink]) REFERENCES [GENMoneda] ([intGENMonedaKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intGENCondicionPagoLink] FOREIGN KEY([intGENCondicionPagoLink]) REFERENCES [GENCondicionPago] ([intGENCondicionPagoKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intGENFormaPagoLink] FOREIGN KEY([intGENFormaPagoLink]) REFERENCES [GENFormaPago] ([intGENFormaPagoKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intGENUbicacionLink] FOREIGN KEY([intGENUbicacionLink]) REFERENCES [GENUbicacion] ([intGENUbicacionKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intCOMDetRequisicionCotizacionLink] FOREIGN KEY([intCOMDetRequisicionCotizacionLink]) REFERENCES [COMDetRequisicionCotizacion] ([intCOMDetRequisicionCotizacionKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intSEGUsuarioCompradorLink] FOREIGN KEY([intSEGUsuarioCompradorLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey]), 
	CONSTRAINT [FK_COMMastOrdenCompra_intGENEstatusLink] FOREIGN KEY([intGENEstatusLink]) REFERENCES [GENEstatus] ([intGENEstatusKey])
);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intCOMDetRequisicionCotizacionLink] ON [COMMastOrdenCompra] ([intCOMDetRequisicionCotizacionLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intCOMMastProveedorLink] ON [COMMastOrdenCompra] ([intCOMMastProveedorLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intCOMTipoCompraLink] ON [COMMastOrdenCompra] ([intCOMTipoCompraLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intGENCondicionPagoLink] ON [COMMastOrdenCompra] ([intGENCondicionPagoLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intGENEstatusLink] ON [COMMastOrdenCompra] ([intGENEstatusLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intGENFormaPagoLink] ON [COMMastOrdenCompra] ([intGENFormaPagoLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intGENMonedaLink] ON [COMMastOrdenCompra] ([intGENMonedaLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intGENUbicacionLink] ON [COMMastOrdenCompra] ([intGENUbicacionLink]);
GO

CREATE INDEX [IX_COMMastOrdenCompra_intSEGUsuarioCompradorLink] ON [COMMastOrdenCompra] ([intSEGUsuarioCompradorLink]);
GO

CREATE TABLE [COMDetOrdenCompra] (
	[intCOMDetOrdenCompraKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastOrdenCompraLink] INTEGER NOT NULL, 
	[intPartida] INTEGER NOT NULL, 
	[intCOMDetRequisicionLink] INTEGER NOT NULL, 
	[intINVMaterialLink] INTEGER NULL, 
	[intCOMServicioLink] INTEGER NULL, 
	[vchDescripcion] VARCHAR(500) NULL, 
	[intGENUnidadMedidaLink] INTEGER NOT NULL, 
	[intPTOCentroCostoLink] INTEGER NOT NULL, 
	[intPTOCuentaContableLink] INTEGER NOT NULL, 
	[decCantidad] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decPrecioUnitario] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[decSubtotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTasaIVA] NUMERIC(9, 4) NOT NULL DEFAULT 0, 
	[decIVA] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTasaRetencionIVA] NUMERIC(9, 4) NOT NULL DEFAULT 0, 
	[decRetencionIVA] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTasaRetencionISR] NUMERIC(9, 4) NOT NULL DEFAULT 0, 
	[decRetencionISR] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decTotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decCantidadRecibida] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetOrdenCompra] PRIMARY KEY ([intCOMDetOrdenCompraKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intCOMMastOrdenCompraLink] FOREIGN KEY([intCOMMastOrdenCompraLink]) REFERENCES [COMMastOrdenCompra] ([intCOMMastOrdenCompraKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intCOMDetRequisicionLink] FOREIGN KEY([intCOMDetRequisicionLink]) REFERENCES [COMDetRequisicion] ([intCOMDetRequisicionKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intINVMaterialLink] FOREIGN KEY([intINVMaterialLink]) REFERENCES [INVMaterial] ([intINVMaterialKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intCOMServicioLink] FOREIGN KEY([intCOMServicioLink]) REFERENCES [COMServicio] ([intCOMServicioKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intGENUnidadMedidaLink] FOREIGN KEY([intGENUnidadMedidaLink]) REFERENCES [GENUnidadMedida] ([intGENUnidadMedidaKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intPTOCentroCostoLink] FOREIGN KEY([intPTOCentroCostoLink]) REFERENCES [PTOCentroCosto] ([intPTOCentroCostoKey]), 
	CONSTRAINT [FK_COMDetOrdenCompra_intPTOCuentaContableLink] FOREIGN KEY([intPTOCuentaContableLink]) REFERENCES [PTOCuentaContable] ([intPTOCuentaContableKey])
);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intCOMDetRequisicionLink] ON [COMDetOrdenCompra] ([intCOMDetRequisicionLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intCOMMastOrdenCompraLink] ON [COMDetOrdenCompra] ([intCOMMastOrdenCompraLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intCOMServicioLink] ON [COMDetOrdenCompra] ([intCOMServicioLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intGENUnidadMedidaLink] ON [COMDetOrdenCompra] ([intGENUnidadMedidaLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intINVMaterialLink] ON [COMDetOrdenCompra] ([intINVMaterialLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intPTOCentroCostoLink] ON [COMDetOrdenCompra] ([intPTOCentroCostoLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompra_intPTOCuentaContableLink] ON [COMDetOrdenCompra] ([intPTOCuentaContableLink]);
GO

CREATE TABLE [COMDetOrdenCompraAutorizacion] (
	[intCOMDetOrdenCompraAutorizacionKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastOrdenCompraLink] INTEGER NOT NULL, 
	[intCOMNivelAutorizacionLink] INTEGER NOT NULL, 
	[intOrden] INTEGER NOT NULL DEFAULT 1, 
	[intPTOCentroCostoLink] INTEGER NULL, 
	[intGENEstatusLink] INTEGER NOT NULL, 
	[intSEGUsuarioAutorizaLink] INTEGER NULL, 
	[dtmFechaAutoriza] DATETIME2(0) NULL, 
	[vchComentario] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetOrdenCompraAutorizacion] PRIMARY KEY ([intCOMDetOrdenCompraAutorizacionKey]), 
	CONSTRAINT [FK_COMDetOrdenCompraAutorizacion_intCOMMastOrdenCompraLink] FOREIGN KEY([intCOMMastOrdenCompraLink]) REFERENCES [COMMastOrdenCompra] ([intCOMMastOrdenCompraKey]), 
	CONSTRAINT [FK_COMDetOrdenCompraAutorizacion_intCOMNivelAutorizacionLink] FOREIGN KEY([intCOMNivelAutorizacionLink]) REFERENCES [COMNivelAutorizacion] ([intCOMNivelAutorizacionKey]), 
	CONSTRAINT [FK_COMDetOrdenCompraAutorizacion_intPTOCentroCostoLink] FOREIGN KEY([intPTOCentroCostoLink]) REFERENCES [PTOCentroCosto] ([intPTOCentroCostoKey]), 
	CONSTRAINT [FK_COMDetOrdenCompraAutorizacion_intGENEstatusLink] FOREIGN KEY([intGENEstatusLink]) REFERENCES [GENEstatus] ([intGENEstatusKey]), 
	CONSTRAINT [FK_COMDetOrdenCompraAutorizacion_intSEGUsuarioAutorizaLink] FOREIGN KEY([intSEGUsuarioAutorizaLink]) REFERENCES [SEGUsuario] ([intSEGUsuarioKey])
);
GO

CREATE INDEX [IX_COMDetOrdenCompraAutorizacion_intCOMMastOrdenCompraLink] ON [COMDetOrdenCompraAutorizacion] ([intCOMMastOrdenCompraLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompraAutorizacion_intCOMNivelAutorizacionLink] ON [COMDetOrdenCompraAutorizacion] ([intCOMNivelAutorizacionLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompraAutorizacion_intGENEstatusLink] ON [COMDetOrdenCompraAutorizacion] ([intGENEstatusLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompraAutorizacion_intPTOCentroCostoLink] ON [COMDetOrdenCompraAutorizacion] ([intPTOCentroCostoLink]);
GO

CREATE INDEX [IX_COMDetOrdenCompraAutorizacion_intSEGUsuarioAutorizaLink] ON [COMDetOrdenCompraAutorizacion] ([intSEGUsuarioAutorizaLink]);
GO

CREATE TABLE [COMMastEntrada] (
	[intCOMMastEntradaKey] INTEGER NOT NULL IDENTITY, 
	[vchFolio] VARCHAR(20) NOT NULL, 
	[dteFecha] DATETIME NOT NULL, 
	[intCOMTipoCompraLink] INTEGER NOT NULL, 
	[intCOMMastOrdenCompraLink] INTEGER NOT NULL, 
	[intINVAlmacenLink] INTEGER NULL, 
	[vchFactura] VARCHAR(50) NULL, 
	[vchRemision] VARCHAR(50) NULL, 
	[vchObservaciones] VARCHAR(1000) NULL, 
	[decTipoCambio] NUMERIC(18, 6) NOT NULL DEFAULT 1, 
	[decSubtotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decSubtotalMonedaBase] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[intGENEstatusLink] INTEGER NOT NULL, 
	[vchMotivoCancelacion] VARCHAR(500) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMMastEntrada] PRIMARY KEY ([intCOMMastEntradaKey]), 
	CONSTRAINT [UQ_COMMastEntrada_vchFolio] UNIQUE ([vchFolio]), 
	CONSTRAINT [FK_COMMastEntrada_intCOMTipoCompraLink] FOREIGN KEY([intCOMTipoCompraLink]) REFERENCES [COMTipoCompra] ([intCOMTipoCompraKey]), 
	CONSTRAINT [FK_COMMastEntrada_intCOMMastOrdenCompraLink] FOREIGN KEY([intCOMMastOrdenCompraLink]) REFERENCES [COMMastOrdenCompra] ([intCOMMastOrdenCompraKey]), 
	CONSTRAINT [FK_COMMastEntrada_intINVAlmacenLink] FOREIGN KEY([intINVAlmacenLink]) REFERENCES [INVAlmacen] ([intINVAlmacenKey]), 
	CONSTRAINT [FK_COMMastEntrada_intGENEstatusLink] FOREIGN KEY([intGENEstatusLink]) REFERENCES [GENEstatus] ([intGENEstatusKey])
);
GO

CREATE INDEX [IX_COMMastEntrada_intCOMMastOrdenCompraLink] ON [COMMastEntrada] ([intCOMMastOrdenCompraLink]);
GO

CREATE INDEX [IX_COMMastEntrada_intCOMTipoCompraLink] ON [COMMastEntrada] ([intCOMTipoCompraLink]);
GO

CREATE INDEX [IX_COMMastEntrada_intGENEstatusLink] ON [COMMastEntrada] ([intGENEstatusLink]);
GO

CREATE INDEX [IX_COMMastEntrada_intINVAlmacenLink] ON [COMMastEntrada] ([intINVAlmacenLink]);
GO

CREATE TABLE [COMDetEntrada] (
	[intCOMDetEntradaKey] INTEGER NOT NULL IDENTITY, 
	[intCOMMastEntradaLink] INTEGER NOT NULL, 
	[intCOMDetOrdenCompraLink] INTEGER NOT NULL, 
	[decCantidad] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decPorcentajeAvance] NUMERIC(9, 4) NOT NULL DEFAULT 0, 
	[decPrecioUnitario] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[decSubtotal] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decCostoUnitarioMonedaBase] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_COMDetEntrada] PRIMARY KEY ([intCOMDetEntradaKey]), 
	CONSTRAINT [FK_COMDetEntrada_intCOMMastEntradaLink] FOREIGN KEY([intCOMMastEntradaLink]) REFERENCES [COMMastEntrada] ([intCOMMastEntradaKey]), 
	CONSTRAINT [FK_COMDetEntrada_intCOMDetOrdenCompraLink] FOREIGN KEY([intCOMDetOrdenCompraLink]) REFERENCES [COMDetOrdenCompra] ([intCOMDetOrdenCompraKey])
);
GO

CREATE INDEX [IX_COMDetEntrada_intCOMDetOrdenCompraLink] ON [COMDetEntrada] ([intCOMDetOrdenCompraLink]);
GO

CREATE INDEX [IX_COMDetEntrada_intCOMMastEntradaLink] ON [COMDetEntrada] ([intCOMMastEntradaLink]);
GO

CREATE TABLE [INVCapaInventario] (
	[intINVCapaInventarioKey] INTEGER NOT NULL IDENTITY, 
	[intINVAlmacenLink] INTEGER NOT NULL, 
	[intINVMaterialLink] INTEGER NOT NULL, 
	[dtmFecha] DATETIME2(0) NOT NULL, 
	[decCantidadOriginal] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decCantidadDisponible] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decCostoUnitario] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[intCOMDetEntradaLink] INTEGER NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVCapaInventario] PRIMARY KEY ([intINVCapaInventarioKey]), 
	CONSTRAINT [FK_INVCapaInventario_intINVAlmacenLink] FOREIGN KEY([intINVAlmacenLink]) REFERENCES [INVAlmacen] ([intINVAlmacenKey]), 
	CONSTRAINT [FK_INVCapaInventario_intINVMaterialLink] FOREIGN KEY([intINVMaterialLink]) REFERENCES [INVMaterial] ([intINVMaterialKey]), 
	CONSTRAINT [FK_INVCapaInventario_intCOMDetEntradaLink] FOREIGN KEY([intCOMDetEntradaLink]) REFERENCES [COMDetEntrada] ([intCOMDetEntradaKey])
);
GO

CREATE INDEX [IX_INVCapaInventario_intCOMDetEntradaLink] ON [INVCapaInventario] ([intCOMDetEntradaLink]);
GO

CREATE INDEX [IX_INVCapaInventario_intINVAlmacenLink_intINVMaterialLink_dtmFecha] ON [INVCapaInventario] ([intINVAlmacenLink], [intINVMaterialLink], [dtmFecha]);
GO

CREATE TABLE [INVMovimiento] (
	[bigINVMovimientoKey] BIGINT NOT NULL IDENTITY, 
	[intINVAlmacenLink] INTEGER NOT NULL, 
	[intINVMaterialLink] INTEGER NOT NULL, 
	[intINVTipoMovimientoLink] INTEGER NOT NULL, 
	[intINVCapaInventarioLink] INTEGER NULL, 
	[dtmFecha] DATETIME2(0) NOT NULL, 
	[decCantidad] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[decCostoUnitario] NUMERIC(18, 6) NOT NULL DEFAULT 0, 
	[decImporte] NUMERIC(18, 2) NOT NULL DEFAULT 0, 
	[decExistenciaResultante] NUMERIC(18, 4) NOT NULL DEFAULT 0, 
	[vchDocumento] VARCHAR(10) NULL, 
	[intDocumentoLink] INTEGER NULL, 
	[vchFolioDocumento] VARCHAR(20) NULL, 
	[bitActivo] BIT NOT NULL DEFAULT 1, 
	[intSEGUsuarioCreaLink] INTEGER NULL, 
	[dtmFechaCrea] DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), 
	[intSEGUsuarioModificaLink] INTEGER NULL, 
	[dtmFechaModifica] DATETIME2(0) NULL, 
	CONSTRAINT [PK_INVMovimiento] PRIMARY KEY ([bigINVMovimientoKey]), 
	CONSTRAINT [FK_INVMovimiento_intINVAlmacenLink] FOREIGN KEY([intINVAlmacenLink]) REFERENCES [INVAlmacen] ([intINVAlmacenKey]), 
	CONSTRAINT [FK_INVMovimiento_intINVMaterialLink] FOREIGN KEY([intINVMaterialLink]) REFERENCES [INVMaterial] ([intINVMaterialKey]), 
	CONSTRAINT [FK_INVMovimiento_intINVTipoMovimientoLink] FOREIGN KEY([intINVTipoMovimientoLink]) REFERENCES [INVTipoMovimiento] ([intINVTipoMovimientoKey]), 
	CONSTRAINT [FK_INVMovimiento_intINVCapaInventarioLink] FOREIGN KEY([intINVCapaInventarioLink]) REFERENCES [INVCapaInventario] ([intINVCapaInventarioKey])
);
GO

CREATE INDEX [IX_INVMovimiento_intINVAlmacenLink_intINVMaterialLink_dtmFecha] ON [INVMovimiento] ([intINVAlmacenLink], [intINVMaterialLink], [dtmFecha]);
GO

CREATE INDEX [IX_INVMovimiento_intINVCapaInventarioLink] ON [INVMovimiento] ([intINVCapaInventarioLink]);
GO

CREATE INDEX [IX_INVMovimiento_intINVTipoMovimientoLink] ON [INVMovimiento] ([intINVTipoMovimientoLink]);
GO

